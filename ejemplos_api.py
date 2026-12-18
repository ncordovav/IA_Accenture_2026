"""Ejemplos que ilustran la API. Se ejecutan al generar docs/api.md.

Cada ejemplo es una peticion real: la respuesta que aparece en la
documentacion es la que el servicio devuelve, no una que se escribio
a mano.
"""

EJEMPLOS = [
    {
        "id": "E-01",
        "titulo": "El servicio esta listo",
        "metodo": "GET",
        "ruta": "/salud",
    },
    {
        "id": "E-02",
        "titulo": "Una pregunta que el corpus responde",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {"pregunta": "¿Cuál es la dirección del Registro Civil de Ñuñoa?"},
    },
    {
        "id": "E-03",
        "titulo": "Una pregunta que el corpus no cubre",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {"pregunta": "¿Cuál es la dirección de la Municipalidad de Maipú?"},
    },
    {
        "id": "E-04",
        "titulo": "Falta el campo pregunta",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {"question": "dirección ChileAtiende Providencia"},
    },
]
