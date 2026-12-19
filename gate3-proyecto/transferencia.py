"""Registro de la prueba de transferencia con un companero.

Una persona que no conoce el proyecto lo pone en marcha usando solo
el README y docs/api.md, mientras quien lo hizo la observa sin
ayudarla. Aqui se anota lo que paso, no lo que se quiso decir.
"""

LECTOR = "Ninotschka, en Windows 11"
META = {"minutos": 30, "preguntas": 0}
CAUSAS = ("documentacion", "entorno", "expectativa", "producto")
ESTADOS = ("resuelta", "declarada")

PASADAS = [
    {"numero": 1, "minutos": 40, "preguntas_al_autor": 4, "llego_a_respuesta": True},
    {"numero": 2, "minutos": 15, "preguntas_al_autor": 0, "llego_a_respuesta": True},
]

OBSERVACIONES = [
    {
        "id": "T-01",
        "pasada": 1,
        "momento": "copiar el .env.example",
        "que_paso": "Contenido del archivo no correspondia a lo indicado en el README.",
        "pregunto": True,
        "causa": "documentacion",
        "arreglo": "Correccion de archivo .env.example.",
        "verificacion": ("README.md", ".env.example"),
        "estado": "resuelta",
    },
    {
        "id": "T-02",
        "pasada": 1,
        "momento": "levantar Docker",
        "que_paso": "El archivo README no indicaba que se debia tener instalado Docker Desktop.",
        "pregunto": True,
        "causa": "documentacion",
        "arreglo": "Correccion de archivo README.",
        "verificacion": ("README.md", "Docker Desktop"),
        "estado": "resuelta",
    },
    {
        "id": "T-03",
        "pasada": 1,
        "momento": "levantar Uvicorn",
        "que_paso": "El archivo README no indicaba los comandos para levantar Uvicorn.",
        "pregunto": True,
        "causa": "documentacion",
        "arreglo": "Correccion de archivo README.",
        "verificacion": ("README.md", "Powershell"),
        "estado": "resuelta",
    },
    {
        "id": "T-04",
        "pasada": 1,
        "momento": "verificar que los puestos esten libres",
        "que_paso": "El archivo README no indicaba los comandos para verificar que los puestos esten libres.",
        "pregunto": True,
        "causa": "documentacion",
        "arreglo": "Correccion de archivo README.",
        "verificacion": ("README.md", "Powershell"),
        "estado": "resuelta",
    },
    {
        "id": "T-05",
        "pasada": 1,
        "momento": "consultar una comuna fuera del corpus",
        "que_paso": "El servicio no puede responder con respaldo cuando la comuna o servicio no esta incluido en el corpus.",
        "pregunto": False,
        "causa": "producto",
        "arreglo": "Se declara como limitacion del alcance del corpus.",
        "ref": "LIM-01",
        "estado": "declarada",
    },
]
