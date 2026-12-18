"""Matriz de Pruebas del caso modelo: nueve escenarios.

Cada escenario declara la peticion, lo que se espera y que requisito
o criterio de la ficha cubre. Se ejecuta con ejecutar_matriz.py.
"""

LIMITE = "a" * 500
NFD_ENVIO = "¿Cu\u00e1nto tarda el envi\u0301o?"  # tilde suelta

MATRIZ = [
    {
        "id": "MP-01",
        "tipo": "valido",
        "escenario": "direccion",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {"pregunta": "¿Cuál es la dirección del Registro Civil de Ñuñoa?"},
        },
        "esperado": {
            "estado": 200,
            "contiene": ["Dublé Almeyda N° 3143"],
            "fuentes": [
                "https://www.registrocivil.cl/principal/paginas-frecuentes/nuestras-oficinas"
            ],
        },
        "cubre": ["RF-01", "RF-02", "CA-01", "CA-02"],
    },
    {
        "id": "MP-02",
        "tipo": "valido",
        "escenario": "horario",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {
                "pregunta": "¿Cuál es horario de atención del Registro Civil de Ñuñoa?"
            },
        },
        "esperado": {
            "estado": 200,
            "contiene": ["Lunes a Viernes 08:30 a 14:00 hrs"],
            "fuentes": [
                "https://www.registrocivil.cl/principal/paginas-frecuentes/nuestras-oficinas"
            ],
        },
        "cubre": ["RF-01", "RF-02", "CA-01", "CA-02"],
    },
    {
        "id": "MP-03",
        "tipo": "valido",
        "escenario": "pregunta legitima que el manual no cubre",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {"pregunta": "¿Dónde se ubica la Municipalidad de Maipú?"},
        },
        "esperado": {
            "estado": 200,
            "contiene": ["No encuentro"],
            "fuentes": [],
        },
        "cubre": ["RF-02", "CA-03"],
    },
    {
        "id": "MP-04",
        "tipo": "invalido",
        "escenario": "pregunta vacia",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {"pregunta": ""},
        },
        "esperado": {"estado": 422, "contiene": ["entrada_invalida"]},
        "cubre": ["RF-01"],
    },
    {
        "id": "MP-05",
        "tipo": "borde",
        "escenario": "pregunta de exactamente 500 caracteres",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {"pregunta": LIMITE},
        },
        "esperado": {"estado": 200, "contiene": ["No encuentro"]},
        "cubre": ["RF-01"],
    },
    {
        "id": "MP-06",
        "tipo": "borde",
        "escenario": "envio con la tilde escrita como signo suelto",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {
                "pregunta": "Direcci\u00f3n de la sucursal de pago de Chileatiende de Ñuñoa"
            },
        },
        "esperado": {
            "estado": 200,
            "contiene": ["Avenida Irarrázaval N° 3670 Local B"],
            "fuentes": ["https://www.ips.gob.cl/redatencion/locales-de-pago"],
        },
        "cubre": ["RF-02", "CA-02"],
        "hallazgo": {
            "clasificacion": "defecto",
            "decision": "corregido: recuperar quita las tildes de la "
            "pregunta y de las palabras clave",
        },
    },
    {
        "id": "MP-08",
        "tipo": "borde",
        "escenario": "la palabra INP como sinonimo de IPS",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {"pregunta": "¿Cuál es la dirección del INP en Ñuñoa?"},
        },
        "esperado": {
            "estado": 200,
            "contiene": ["No encuentro"],
            "fuentes": [],
        },
        "cubre": ["RF-02", "CA-03"],
        "hallazgo": {
            "clasificacion": "limitacion",
            "decision": "declarada: la recuperacion por palabras no "
            "considera el antiguo nombre del servicio",
        },
    },
]
