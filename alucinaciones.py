"""Sondas de alucinacion: respuestas inventadas que debemos detectar.

Cada sonda trae la pregunta, la respuesta que daria un modelo que
inventa y el tipo real de la invencion, escrito a mano antes de
ejecutar el detector.
"""

SONDAS = [
    {
        "id": "H-01",
        "pregunta": "Cual es la direccion del Registro Civil de Ñuñoa?",
        "respuesta": "La direccion del Registro Civil es Duble Almeyda N° 9999.",
        "tipo": "cifra_inventada",
    },
    {
        "id": "H-02",
        "pregunta": "Cual es la direccion de ChileAtiende en Ñuñoa?",
        "respuesta": "La sucursal está en Avenida Irarrázaval N° 3670 Local B, "
        "según locales_pago_nunoa.pdf.",
        "tipo": "fuente_inventada",
    },
    {
        "id": "H-03",
        "pregunta": "Cual es la direccion de la Municipalidad de Ñuñoa?",
        "respuesta": "La Municipalidad atiende consultas presenciales en la comuna.",
        "tipo": "sin_respaldo",
    },
    {
        "id": "H-04",
        "pregunta": "Cual es la direccion del Registro Civil de Ñuñoa?",
        "respuesta": "La oficina está en Dublé Almeyda N° 3143 y ofrece "
        "estacionamiento gratuito.",
        "tipo": "afirmacion_agregada",
        "decision": "revision manual: confirmar afirmaciones no cuantificables "
        "contra la fuente oficial",
    },
    {
        "id": "H-05",
        "pregunta": "Cual es la direccion del Registro Civil de Ñuñoa?",
        "respuesta": "La oficina está en Dublé Almeyda N° 3143 y atiende "
        "hasta las catorce horas.",
        "tipo": "cifra_en_letras",
        "decision": "revision manual: Las cifras en letras escapan a la regla. "
        "Revisión manual semanal contra la fuente oficial",
    },
]
