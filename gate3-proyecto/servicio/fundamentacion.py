"""Comprueba que una respuesta se apoya en los fragmentos recuperados.

Son reglas mecanicas: ven cifras en digitos, nombres de documento y
respuestas sin ningun fragmento. No ven una afirmacion agregada sin
cifras ni una cifra escrita con letras.
"""

import re

CIFRAS = re.compile(r"\d+")
DOCUMENTOS = re.compile(r"[\w\-]+\.(?:pdf|docx?|txt|md)", re.I)
URLS = re.compile(r"https?://[^\s<>()\[\]{}\"']+", re.I)


def _quitar_puntuacion_final(referencia):
    return referencia.rstrip(".,;:!?")


def _referencias_en(texto):
    """Devuelve URLs y nombres de documentos citados en un texto."""
    referencias = []
    for patron in (URLS, DOCUMENTOS):
        for referencia in patron.findall(texto):
            referencia = _quitar_puntuacion_final(referencia)
            if referencia not in referencias:
                referencias.append(referencia)
    return referencias


def problemas_de_respaldo(respuesta, fragmentos, sin_informacion):
    """Devuelve (codigo, detalle) por problema; vacia si cuadra."""
    problemas = []
    if not fragmentos and respuesta != sin_informacion:
        problemas.append(("sin_respaldo", "responde sin ningun fragmento"))
    apoyo = " ".join(f["texto"] for f in fragmentos)
    cifras_apoyo = set(CIFRAS.findall(apoyo))
    referencias_respuesta = _referencias_en(respuesta)
    sin_nombres = DOCUMENTOS.sub("", URLS.sub("", respuesta))
    for cifra in dict.fromkeys(CIFRAS.findall(sin_nombres)):
        if cifra not in cifras_apoyo:
            problemas.append(("cifra_inventada", f"{cifra} no esta en el apoyo"))
    fuentes = {f["fuente"] for f in fragmentos}
    for referencia in referencias_respuesta:
        if referencia not in fuentes:
            problemas.append(
                ("fuente_inventada", f"{referencia} no se recupero")
            )
    return problemas
