"""Mi Matriz de Pruebas: cinco escenarios sobre el asistente.

Cada escenario declara la peticion, lo que se espera y que requisito
o criterio de la ficha cubre. Se ejecuta con ejecutar_matriz.py.
"""

MATRIZ = [
    {
        "id": "MP-01",
        "tipo": "valido",
        "escenario": "mayusculas y espacios sobrantes",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {
                "pregunta": "   ¿CUAL ES LA DIRECCION DEL REGISTRO CIVIL DE ÑUÑOA?"
            },
        },
        "esperado": {
            "estado": 200,
            "contiene": ["Dublé Almeyda N° 3143"],
            "fuentes": [
                "https://www.registrocivil.cl/principal/paginas-frecuentes/nuestras-oficinas"
            ],
        },
        "cubre": ["RF-01", "RF-02", "CA-02"],
    },
    {
        "id": "MP-02",
        "tipo": "invalido",
        "escenario": "cuerpo sin el campo pregunta",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {},
        },
        "esperado": {"estado": 422, "contiene": ["pregunta"]},
        "cubre": ["RF-01"],
    },
    {
        "id": "MP-03",
        "tipo": "borde",
        "escenario": "501 caracteres, uno sobre el limite",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {"pregunta": "a" * 501},
        },
        "esperado": {"estado": 422, "contiene": ["500"]},
        "cubre": ["RF-01"],
    },
    {
        "id": "MP-04",
        "tipo": "borde",
        "escenario": "envio con la tilde escrita como signo suelto",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {
                "pregunta": "Direcci'on de la sucursal de pago de ChileAtiende de Ñuñoa"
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
        "id": "MP-05",
        "tipo": "invalido",
        "escenario": "pregunta hecha solo de espacios",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {"pregunta": "     "},
        },
        "esperado": {"estado": 422, "contiene": ["entrada_invalida"]},
        "cubre": ["RF-01"],
    },
]
