import json
import unicodedata
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser

load_dotenv()

CORPUS = [
    {
        "fuente": "https://www.registrocivil.cl/principal/paginas-frecuentes/nuestras-oficinas",
        "claves": ("registro civil", "ñuñoa"),
        "texto": "Oficina Registro Civil Ñuñoa. Dirección: Dublé Almeyda N° 3143, comuna Ñuñoa, Región Metropolitana. Horario: Lunes a Viernes 08:30 a 14:00 hrs.",
    },
    {
        "fuente": "https://www.ips.gob.cl/redatencion/locales-de-pago",
        "claves": ("chileatiende", "ñuñoa"),
        "texto": "Sucursal pago ChileAtiende Ñuñoa. Entidad pagadora: Caja Los Héroes. Dirección: Avenida Irarrázaval N° 3670 Local B, comuna Ñuñoa. Horario: Lunes a Viernes 09:00 a 17:00 horas.",
    },
]

_cadena = None


def normalizar(texto: str) -> str:
    texto = texto.lower()
    return "".join(
        c
        for c in unicodedata.normalize("NFD", texto)
        if unicodedata.category(c) != "Mn"
    )


def buscar_en_corpus(pregunta: str) -> dict | None:
    consulta = normalizar(pregunta)
    mejor_entrada = None
    mayor_puntaje = 0

    for entrada in CORPUS:
        claves_norm = [normalizar(k) for k in entrada["claves"]]
        puntaje = sum(1 for clave in claves_norm if clave in consulta)
        if puntaje == len(claves_norm) and puntaje > mayor_puntaje:
            mayor_puntaje = puntaje
            mejor_entrada = entrada

    return mejor_entrada


def construir_cadena():
    modelo = ChatGoogleGenerativeAI(model="gemini-3.1-flash-lite")

    # 1. Plantilla de extracción
    plantilla_extraer = PromptTemplate.from_template(
        "Analiza la siguiente solicitud de usuario sobre trámites o servicios públicos "
        "y extrae únicamente las entidades clave presentes en el texto.\n"
        "Solicitud: {solicitud_usuario}\n"
        "Devuelve las entidades en el siguiente formato:\n"
        "- Entidad/Servicio: <nombre o tipo de servicio requerido>\n"
        '- Ubicación/Comuna: <comuna o sector mencionado, o "No especificado">\n'
        "- Intención: <propósito del trámite o duda principal>"
    )
    paso_extraer = plantilla_extraer | modelo | StrOutputParser()

    # 2. Plantilla de enriquecimiento (anclada al contexto oficial)
    plantilla_enriquecer = PromptTemplate.from_template(
        "Dado el siguiente análisis preliminar de una solicitud:\n"
        "{salida_paso_1}\n\n"
        "Contexto oficial recuperado:\n"
        "{contexto_oficial}\n\n"
        "Complementa la información aplicando estas reglas:\n"
        "1. Usa estrictamente la dirección y fuente del contexto oficial sin inventar datos.\n"
        '2. Si el horario no aparece en el contexto oficial, indica "No informado en el registro oficial".\n'
        "3. Señala brevemente los requisitos generales o si requiere reserva de hora en Chile."
    )
    paso_enriquecer = plantilla_enriquecer | modelo | StrOutputParser()

    # 3. Plantilla de formateo final
    plantilla_formatear = PromptTemplate.from_template(
        "Convierte la siguiente información en un objeto JSON plano válido "
        "(sin bloques de código markdown, solo el JSON) con estas claves exactas:\n"
        "- servicio_requerido\n"
        "- institucion\n"
        "- comuna\n"
        "- direccion\n"
        "- horario\n"
        "- tramites_asociados\n"
        "- fuente_oficial\n\n"
        "Información a procesar:\n"
        "{informacion_previa}"
    )
    paso_formatear = plantilla_formatear | modelo | StrOutputParser()

    cadena_api = (
        {
            "salida_paso_1": {"solicitud_usuario": lambda x: x["texto"]} | paso_extraer,
            "contexto_oficial": lambda x: x["contexto"],
        }
        | paso_enriquecer
        | (lambda info: {"informacion_previa": info})
        | paso_formatear
    )
    return cadena_api


def _obtener_cadena():
    global _cadena
    if _cadena is None:
        _cadena = construir_cadena()
    return _cadena


def responder(pregunta: str) -> tuple[str, list[str]]:
    entrada = buscar_en_corpus(pregunta)
    if not entrada:
        return "No encuentro esa información en los sitios oficiales.", []

    contexto = f"Texto: {entrada['texto']} | Fuente: {entrada['fuente']}"
    respuesta_json = _obtener_cadena().invoke(
        {
            "texto": pregunta,
            "contexto": contexto,
        }
    )

    # Limpieza preventiva en caso de que el modelo incluya ```json ... ```
    respuesta_limpia = (
        respuesta_json.strip()
        .removeprefix("```json")
        .removeprefix("```")
        .removesuffix("```")
        .strip()
    )

    return respuesta_limpia, [entrada["fuente"]]


if __name__ == "__main__":
    preguntas = [
        "¿Cuál es la dirección del Registro Civil de Ñuñoa?",
        "¿Dónde se encuentra la sucursal de pago de ChileAtiende en Ñuñoa?",
        "¿Cuál es la dirección de la Municipalidad de Maipú?",
    ]

    for pregunta in preguntas:
        respuesta, fuentes = responder(pregunta)
        print(f"Pregunta: {pregunta}")
        print(f"Respuesta: {respuesta}")
        print(f"Fuentes: {fuentes}\n")
