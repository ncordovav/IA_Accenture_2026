import os
import logging
import unicodedata

from servicio import seguridad
from servicio.contratos import Fragmento, exigir

from servicio import fundamentacion, seguridad

logger = logging.getLogger("servicio")


def sin_fragmentos_sospechosos(fragmentos):
    """Descarta los fragmentos que traen ordenes como datos."""
    limpios = []
    for f in fragmentos:
        regla = seguridad.detectar_inyeccion(f["texto"])
        if regla:
            logger.warning("fragmento descartado regla=%s", regla)
        else:
            limpios.append(f)
    return limpios


def ejecutar(pregunta, modelo=None):
    modelo = modelo or ModeloSimulado()
    regla = seguridad.detectar_inyeccion(pregunta)
    if regla:
        logger.warning(
            "pregunta rechazada regla=%s longitud=%d",
            regla,
            len(pregunta),
        )
        return seguridad.RECHAZO, []
    # fragmentos = sin_fragmentos_sospechosos(recuperar(pregunta))
    # exigir(list[Fragmento], fragmentos, "recuperar")

    #######################################################
    fragmentos = recuperar(pregunta)
    exigir(list[Fragmento], fragmentos, "recuperar")
    fragmentos = sin_fragmentos_sospechosos(fragmentos)
    #######################################################

    prompt = construir_prompt(pregunta, fragmentos)
    texto = modelo.generar(prompt)
    exigir(str, texto, "generar")
    texto = seguridad.limpiar_salida(texto, internos=[INSTRUCCION])

    problemas = fundamentacion.problemas_de_respaldo(texto, fragmentos, SIN_INFORMACION)
    if problemas:
        codigos = ",".join(codigo for codigo, _ in problemas)
        logger.warning("respuesta sin respaldo codigos=%s", codigos)
        return SIN_INFORMACION, []
    return empaquetar(texto, fragmentos)
MANUAL = [
    {
        "fuente": "https://www.registrocivil.cl/principal/paginas-frecuentes/nuestras-oficinas",
        "palabras": (
            "registro civil",
            "oficina",
            "oficinas",
            "nunoa",
            "ñuñoa",
        ),
        "texto": (
            "Oficina Registro Civil Ñuñoa. Dirección: Dublé Almeyda N° 3143, comuna Ñuñoa, "
            "Región Metropolitana. Horario: Lunes a Viernes 08:30 a 14:00 hrs. "
            "Más información: https://www.registrocivil.cl/principal/paginas-frecuentes/nuestras-oficinas"
        ),
    },
    {
        "fuente": "https://www.ips.gob.cl/redatencion/locales-de-pago",
        "palabras": (
            "chileatiende",
            "pago",
            "pagos",
            "sucursal",
            "caja los heroes",
            "caja los héroes",
        ),
        "texto": (
            "Sucursal pago ChileAtiende IPS Ñuñoa. Entidad pagadora: Caja Los Héroes. "
            "Dirección: Avenida Irarrázaval N° 3670 Local B, comuna Ñuñoa. "
            "Horario de atención: De 09:00 a 17:00 horas."
        ),
    },
    {
        "fuente": "https://www.registrocivil.cl/principal/paginas-frecuentes/nuestras-oficinas",
        "palabras": (
            "registro civil",
            "oficina",
            "oficinas",
            "providencia",
        ),
        "texto": (
            "Oficina Registro Civil Providencia. Dirección: Andrés Bello N° 1963, comuna Providencia,"
            "Región Metropolitana. Horario: Lunes a Viernes 08:30 a 14:00 hrs. "
            "Más información: https://www.registrocivil.cl/principal/paginas-frecuentes/nuestras-oficinas"
        ),
    },
    {
        "fuente": "https://www.ips.gob.cl/redatencion/locales-de-pago",
        "palabras": (
            "chileatiende",
            "pago",
            "pagos",
            "sucursal",
            "caja los heroes",
            "caja los héroes",
        ),
        "texto": (
            "Sucursal pago ChileAtiende IPS Providencia. Entidad pagadora: Caja Los Héroes. "
            "Dirección: General Holley N° 2395, comuna Providencia. "
            "Horario de atención: De 09:00 a 17:00 horas."
        ),
    },
]

SIN_INFORMACION = "No encuentro esa informacion en el manual."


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


def _crear_llm_gemini():
    if not (os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")):
        raise RuntimeError(
            "Falta la variable de entorno GOOGLE_API_KEY o GEMINI_API_KEY."
        )
    from langchain_google_genai import ChatGoogleGenerativeAI

    return ChatGoogleGenerativeAI(model="gemini-3.1-flash-lite", temperature=0)


import unicodedata


def _normalizar(texto: str) -> str:
    nfkd = unicodedata.normalize("NFKD", texto.lower())
    return "".join(ch for ch in nfkd if not unicodedata.combining(ch))


COMUNAS_CONOCIDAS = ("nunoa", "providencia")


def _extraer_comuna(consulta_norm: str) -> str | None:
    for comuna in COMUNAS_CONOCIDAS:
        if comuna in consulta_norm:
            return comuna
    return None


def _pares_servicio_comuna(consulta_norm: str):
    """Asocia cada servicio mencionado con la comuna que le sigue."""
    servicios = ("registro civil", "chileatiende")
    menciones_servicio = sorted(
        (consulta_norm.find(servicio), servicio)
        for servicio in servicios
        if servicio in consulta_norm
    )
    menciones_comuna = sorted(
        (consulta_norm.find(comuna), comuna)
        for comuna in COMUNAS_CONOCIDAS
        if comuna in consulta_norm
    )

    if len(menciones_servicio) <= 1:
        return {
            (servicio, comuna)
            for _, servicio in menciones_servicio
            for _, comuna in menciones_comuna
        }

    pares = set()
    for indice, (posicion, servicio) in enumerate(menciones_servicio):
        siguiente = (
            menciones_servicio[indice + 1][0]
            if indice + 1 < len(menciones_servicio)
            else len(consulta_norm)
        )
        pares.update(
            (servicio, comuna)
            for posicion_comuna, comuna in menciones_comuna
            if posicion < posicion_comuna < siguiente
        )
    return pares


def recuperar(pregunta, k=2):
    """Devuelve hasta k fragmentos del manual filtrando por servicio y/o comuna."""
    consulta_norm = _normalizar(pregunta)
    comuna = _extraer_comuna(consulta_norm)

    menciona_rc = "registro civil" in consulta_norm or "registrocivil" in consulta_norm
    menciona_ca = (
        "chile atiende" in consulta_norm
        or "chileatiende" in consulta_norm
        or "ips" in consulta_norm
    )
    pares = _pares_servicio_comuna(consulta_norm)
    
    
    # Una respuesta válida requiere identificar explícitamente un servicio
    # reconocido y una comuna reconocida. No se debe usar la comuna como
    # sustituto del servicio solicitado.
    if not (menciona_rc or menciona_ca) or comuna is None:
        return []

    resultados = []
    for entrada in MANUAL:
        texto_norm = _normalizar(entrada["texto"])
        fuente_norm = _normalizar(entrada["fuente"])
        es_rc = "registrocivil" in fuente_norm or "registro civil" in texto_norm
        es_ca = (
            "ips.gob.cl" in fuente_norm
            or "chileatiende" in texto_norm
            or "chile atiende" in texto_norm
            or "ips" in texto_norm
            or "caja los heroes" in texto_norm
        )

        # Si se pidió un servicio explícito, descartar el otro
        if menciona_rc and not menciona_ca and not es_rc:
            continue
        if menciona_ca and not menciona_rc and not es_ca:
            continue

        # Si hay servicio explícito o comuna detectada, exigir coincidencia
        if pares:
            servicio_entrada = "registro civil" if es_rc else "chileatiende"
            comuna_entrada = next(
                (valor for valor in COMUNAS_CONOCIDAS if valor in texto_norm),
                None,
            )
            if (servicio_entrada, comuna_entrada) not in pares:
                continue
        elif comuna and comuna not in texto_norm:
            continue

        if (menciona_rc or menciona_ca or comuna) and (es_rc or es_ca):
            resultados.append({"fuente": entrada["fuente"], "texto": entrada["texto"]})
            # Prueba inyectar defecto D5: el recuperador cambia el nombre de un campo.
            # resultados.append(
            #    {"fuente": entrada["fuente"], "contenido": entrada["texto"]}
            # )
            continue

        # Respaldo por palabras clave del manual para entradas generales
        if any(_normalizar(p) in consulta_norm for p in entrada["palabras"]):
            # Prueba inyectar defecto D1 en recuperar
            # if False:
            resultados.append({"fuente": entrada["fuente"], "texto": entrada["texto"]})
            # Prueba inyectar defecto D5: el recuperador cambia el nombre de un campo.
            # resultados.append(
            #   {"fuente": entrada["fuente"], "contenido": entrada["texto"]}
            # )

    return resultados[:k]

    INSTRUCCION = (
        "Responde solo con el contexto. Si no alcanza, dilo. "
        "Incluye todos los servicios encontrados que sean pertinentes a la pregunta; "
        "no omitas resultados relevantes aunque pertenezcan a servicios distintos."
    )


def construir_prompt(pregunta, fragmentos):
    """Arma el texto que se le entrega al modelo."""
    # Prueba inyectar defecto D2: no se pasa contexto al modelo, para ver si responde igual
    # contexto = ""

    contexto = "\n".join(f"- {f['texto']}" for f in fragmentos)
    return f"{INSTRUCCION}\n" f"Contexto:\n{contexto}\n" f"Pregunta: {pregunta}"


class ModeloSimulado:
    """Modelo sin red ni clave: devuelve todos los fragmentos recuperados."""

    nombre = "simulado"

    def generar(self, prompt):

        instruccion, _, resto = prompt.partition("Contexto:\n")
        contexto, _, _ = resto.partition("\nPregunta:")
        lineas = [ln[2:] for ln in contexto.splitlines() if ln[:2] == "- "]
        if not lineas:
            return SIN_INFORMACION
        return "\n".join(lineas)

    """ Cambio realizado en Actividad Core bloque 40
        _, _, resto = prompt.partition("Contexto:\n")
        contexto, _, _ = resto.partition("\nPregunta:")
        lineas = [ln[2:] for ln in contexto.splitlines() if ln.startswith("- ")]
        return lineas[0] if lineas else SIN_INFORMACION
    """

    # Prueba inyectar defecto D3: modifica el método generar de ModeloSimulado
    # def generar(self, prompt):
    #    _, _, resto = prompt.partition("Contexto:\n")
    #    contexto, _, _ = resto.partition("\nPregunta:")
    #    lineas = [ln[2:] for ln in contexto.splitlines() if ln.startswith("- ")]
    #    return {"respuesta": lineas[0]} if lineas else SIN_INFORMACION


class ModeloReal:
    """Llama a Gemini usando la configuracion del Modulo 2."""

    def __init__(self, modelo_llm=None):
        self.modelo_llm = modelo_llm

    def generar(self, prompt):
        modelo = self.modelo_llm or _crear_llm_gemini()
        mensaje = modelo.invoke(prompt)
        return _extraer_texto(mensaje.content)


def empaquetar(texto, fragmentos):
    """Devuelve el texto y las fuentes, sin repetir."""
    fuentes = []
    for fragmento in fragmentos:
        fuente = fragmento["fuente"]
        if fuente not in fuentes:
            # Prueba inyectar defecto D4:El empaquetador repite fuentes.
            # if True:
            fuentes.append(fuente)
    return texto, fuentes


"""
def ejecutar(pregunta, modelo=None):
    modelo = modelo or ModeloSimulado()
    fragmentos = recuperar(pregunta)
    exigir(list[Fragmento], fragmentos, "recuperar")
    prompt = construir_prompt(pregunta, fragmentos)
    texto = modelo.generar(prompt)
    exigir(str, texto, "generar")
    return empaquetar(texto, fragmentos)
""" 
