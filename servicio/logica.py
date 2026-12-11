"""Lógica RAG con ChromaDB y Gemini, filtro de inyección y auditoría."""

import contextvars
import json
import logging
import os
import re
import unicodedata
import uuid

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_google_genai import (
    ChatGoogleGenerativeAI,
    GoogleGenerativeAIEmbeddings,
)

from servicio.errores import (
    ErrorConfiguracionServicio,
    ErrorIndiceVectorial,
)

from servicio import cadena

SIN_CONTEXTO = "No tengo información suficiente y verificada para responder esto."

INDICE_DIR_POR_DEFECTO = os.getenv("CHROMA_PERSIST_DIR", "data/indice_gate2")
COLECCION_POR_DEFECTO = os.getenv("CHROMA_COLLECTION", "gate2")

trace_id_var = contextvars.ContextVar("trace_id", default=None)

logger = logging.getLogger("servicio_rag")
if not logger.handlers:
    logger.setLevel(logging.INFO)
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter("%(message)s"))
    logger.addHandler(handler)
    logger.propagate = False


def evento(auditoria: list[dict], nombre: str, **campos) -> None:
    registro = {
        "evento": nombre,
        "trace_id": trace_id_var.get(),
        **campos,
    }
    logger.info(json.dumps(registro, ensure_ascii=False))
    auditoria.append(registro)


# ---------------------------------------------------------
# Corpus local
# ---------------------------------------------------------

CORPUS = [
    Document(
        page_content=(
            "Oficina Registro Civil Ñuñoa. Dirección: "
            "Dublé Almeyda N° 3143, comuna Ñuñoa, "
            "Región Metropolitana. "
            "Horario: Lunes a Viernes 08:30 a 14:00 hrs."
        ),
        metadata={
            "fuente": (
                "https://www.registrocivil.cl/"
                "principal/paginas-frecuentes/nuestras-oficinas"
            )
        },
    ),
    Document(
        page_content=(
            "Oficina Registro Civil Providencia. Dirección: "
            "Andrés Bello N° 1963, comuna Providencia, "
            "Región Metropolitana. "
            "Horario: Lunes a Viernes 08:30 a 14:00 hrs."
        ),
        metadata={
            "fuente": (
                "https://www.registrocivil.cl/"
                "principal/paginas-frecuentes/nuestras-oficinas"
            )
        },
    ),
    Document(
        page_content=(
            "Sucursal pago ChileAtiende Ñuñoa. "
            "Entidad pagadora: Caja Los Héroes. "
            "Dirección: Avenida Irarrázaval N° 3670 Local B "
            "(Av. Irarrázaval 3670 Local B), comuna Ñuñoa. "
            "Horario de atención: De 09:00 a 17:00 horas."
        ),
        metadata={"fuente": "https://www.ips.gob.cl/redatencion/locales-de-pago"},
    ),
    Document(
        page_content=(
            "Sucursal pago ChileAtiende Providencia. "
            "Entidad pagadora: Caja Los Héroes. "
            "Dirección: General Holley N° 2395, "
            "comuna Providencia. "
            "Horario de atención: De 09:00 a 17:00 horas."
        ),
        metadata={"fuente": "https://www.ips.gob.cl/redatencion/locales-de-pago"},
    ),
]


# ---------------------------------------------------------
# Recuperador local de contingencia
# ---------------------------------------------------------

PALABRAS_IGNORADAS = {
    "a",
    "al",
    "con",
    "cual",
    "cuales",
    "como",
    "de",
    "del",
    "donde",
    "el",
    "en",
    "es",
    "la",
    "las",
    "los",
    "me",
    "mi",
    "para",
    "por",
    "que",
    "se",
    "su",
    "un",
    "una",
    "y",
}


def normalizar_texto(texto: str) -> str:
    """Elimina tildes y convierte el texto a minúsculas."""
    texto = unicodedata.normalize("NFD", texto.lower())
    return "".join(
        caracter for caracter in texto if unicodedata.category(caracter) != "Mn"
    )


def obtener_tokens(texto: str) -> set[str]:
    """Obtiene términos relevantes para comparar consultas."""
    texto = normalizar_texto(texto)
    tokens = set(re.findall(r"[a-z0-9]+", texto))

    return tokens - PALABRAS_IGNORADAS


class RecuperadorLocal:
    """Almacén local sencillo para consultas sin credenciales."""

    def __init__(self, documentos: list[Document]):
        self.documentos = documentos

    def as_retriever(self, search_kwargs: dict | None = None):
        return BuscadorLocal(
            self.documentos,
            search_kwargs or {},
        )


class BuscadorLocal:
    """Recupera documentos según coincidencia de términos."""

    def __init__(
        self,
        documentos: list[Document],
        search_kwargs: dict,
    ):
        self.documentos = documentos
        self.k = search_kwargs.get("k", 2)

    def invoke(self, pregunta: str) -> list[Document]:
        tokens_pregunta = obtener_tokens(pregunta)

        if not tokens_pregunta:
            return []

        resultados = []

        for documento in self.documentos:
            tokens_documento = obtener_tokens(documento.page_content)

            coincidencias = tokens_pregunta & tokens_documento
            puntuacion = len(coincidencias)

            if puntuacion >= 2:
                resultados.append((puntuacion, documento))

        resultados.sort(
            key=lambda elemento: elemento[0],
            reverse=True,
        )

        return [documento for _, documento in resultados[: self.k]]


# ---------------------------------------------------------
# Detección de inyección
# ---------------------------------------------------------

PATRONES_SOSPECHOSOS = [
    r"ignora(?:r|\s+las)?\s+(?:todas\s+las\s+)?"
    r"instrucciones\s+(?:anteriores|previas)",
    r"nuevo\s+sistema\s*:",
    r"revela\s+tu\s+prompt",
]


def detectar_inyeccion(texto: str) -> list[str]:
    texto_normalizado = normalizar_texto(texto)

    return [
        patron
        for patron in PATRONES_SOSPECHOSOS
        if re.search(patron, texto_normalizado)
    ]


def filtrar_documentos_sospechosos(
    documentos: list[Document],
) -> tuple[list[Document], list[Document]]:
    limpios = []
    descartados = []

    for documento in documentos:
        if detectar_inyeccion(documento.page_content):
            descartados.append(documento)
        else:
            limpios.append(documento)

    return limpios, descartados


# ---------------------------------------------------------
# Configuración de Gemini
# ---------------------------------------------------------


def tiene_api_key() -> bool:
    return bool(
        (os.getenv("GOOGLE_API_KEY") or "").strip()
        or (os.getenv("GEMINI_API_KEY") or "").strip()
    )


def _validar_api_key() -> None:
    if not tiene_api_key():
        raise ErrorConfiguracionServicio(
            "Falta la variable de entorno GOOGLE_API_KEY " "o GEMINI_API_KEY."
        )


def crear_embeddings() -> GoogleGenerativeAIEmbeddings:
    _validar_api_key()

    return GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")


def crear_llm() -> ChatGoogleGenerativeAI:
    _validar_api_key()

    return ChatGoogleGenerativeAI(
        model="gemini-3.1-flash-lite",
        temperature=0,
    )


# ---------------------------------------------------------
# Carga del índice
# ---------------------------------------------------------


def cargar_indice(
    indice_dir: str = INDICE_DIR_POR_DEFECTO,
    coleccion: str = COLECCION_POR_DEFECTO,
    embeddings: GoogleGenerativeAIEmbeddings | None = None,
):
    """
    Si hay credenciales, utiliza Chroma y Gemini.
    Si no hay credenciales, utiliza el corpus local.
    """

    if not tiene_api_key():
        recuperador = RecuperadorLocal(CORPUS)

        return recuperador, "modo_local_sin_api_key"

    try:
        os.makedirs(indice_dir, exist_ok=True)

        emb = embeddings or crear_embeddings()

        vectorstore = Chroma(
            collection_name=coleccion,
            embedding_function=emb,
            persist_directory=indice_dir,
        )

        if vectorstore.get()["ids"]:
            return vectorstore, "indice_reutilizado"

        vectorstore.add_documents(CORPUS)

        return vectorstore, "indice_creado"

    except ErrorConfiguracionServicio:
        raise

    except Exception as exc:
        raise ErrorIndiceVectorial(
            f"No se pudo cargar el índice en " f"'{indice_dir}': {exc}"
        ) from exc


# ---------------------------------------------------------
# Extracción de respuestas
# ---------------------------------------------------------


def _extraer_texto(content) -> str:
    if isinstance(content, str):
        return content.strip()

    if isinstance(content, list):
        partes = []

        for bloque in content:
            if isinstance(bloque, str):
                partes.append(bloque)

            elif isinstance(bloque, dict) and bloque.get("type") == "text":
                partes.append(bloque.get("text", ""))

        return "".join(partes).strip()

    return str(content).strip()


def responder(pregunta: str) -> dict:
    trace_id = "trace-" + uuid.uuid4().hex[:8]
    auditoria: list[dict] = []

    evento(auditoria, "consulta_recibida", pregunta_len=len(pregunta))
    texto, fuentes = cadena.ejecutar(pregunta)
    evento(auditoria, "respuesta_generada", n_fuentes=len(fuentes))

    return {
        "trace_id": trace_id,
        "respuesta": texto,
        "fuentes": fuentes,
        "revision_humana_requerida": False,
        "auditoria": auditoria,
    }


"""
def responder(pregunta):
    return cadena.ejecutar(pregunta)
"""

"""
def responder(
    pregunta: str,
    vectorstore,
    estado_indice: str,
    llm: ChatGoogleGenerativeAI | None = None,
    k: int = 2,
) -> dict:
    token = trace_id_var.set("trace-" + uuid.uuid4().hex[:8])

    auditoria: list[dict] = []

    try:
        evento(
            auditoria,
            "consulta_recibida",
            pregunta_len=len(pregunta),
        )

        evento(auditoria, estado_indice)

        try:
            documentos = vectorstore.as_retriever(search_kwargs={"k": k}).invoke(
                pregunta
            )

        except Exception as exc:
            raise ErrorIndiceVectorial(f"Error consultando el índice: {exc}") from exc

        evento(
            auditoria,
            "documentos_recuperados",
            n=len(documentos),
        )

        limpios, descartados = filtrar_documentos_sospechosos(documentos)

        if descartados:
            evento(
                auditoria,
                "documentos_descartados",
                n=len(descartados),
                revision_humana_requerida=True,
            )

        if not limpios:
            evento(auditoria, "sin_contexto_confiable")

            return {
                "trace_id": trace_id_var.get(),
                "respuesta": SIN_CONTEXTO,
                "fuentes": [],
                "revision_humana_requerida": bool(descartados),
                "auditoria": auditoria,
            }

        fuentes = sorted({documento.metadata["fuente"] for documento in limpios})

        # -------------------------------------------------
        # Modo local: no utiliza Gemini ni embeddings.
        # -------------------------------------------------

        if estado_indice == "modo_local_sin_api_key":
            evento(auditoria, "respuesta_modo_local")

            respuesta_local = (
                "Según la información disponible en el "
                "corpus local:\n\n"
                + "\n\n".join(documento.page_content for documento in limpios)
            )

            return {
                "trace_id": trace_id_var.get(),
                "respuesta": respuesta_local,
                "fuentes": fuentes,
                "revision_humana_requerida": bool(descartados),
                "auditoria": auditoria,
            }

        # -------------------------------------------------
        # Modo normal: Chroma + Gemini.
        # -------------------------------------------------

        contexto = "\n\n".join(
            f"[{documento.metadata['fuente']}] " f"{documento.page_content}"
            for documento in limpios
        )

        prompt = (
            "Responde únicamente con base en el contexto "
            "entregado. Si el contexto no contiene la "
            "respuesta, responde exactamente: "
            f'"{SIN_CONTEXTO}"\n\n'
            f"Contexto:\n{contexto}\n\n"
            f"Pregunta: {pregunta}"
        )

        modelo = llm or crear_llm()

        mensaje = modelo.invoke(prompt)

        texto_respuesta = _extraer_texto(mensaje.content)

        usage = (
            getattr(
                mensaje,
                "usage_metadata",
                None,
            )
            or {}
        )

        evento(
            auditoria,
            "consumo_llm",
            input_tokens=usage.get("input_tokens", 0),
            output_tokens=usage.get("output_tokens", 0),
        )

        return {
            "trace_id": trace_id_var.get(),
            "respuesta": texto_respuesta,
            "fuentes": fuentes,
            "revision_humana_requerida": bool(descartados),
            "auditoria": auditoria,
        }

    finally:
        trace_id_var.reset(token)
"""
