LARGA = "a" * 600

ESCENARIOS = [
    {
        "id": "E-01",
        "categoria": "frecuente",
        "descripcion": "registro civil",
        "pregunta": "Cual es la direccion del Registro Civil de Ñuñoa?",
        "estado": 200,
        "contiene": ["Dublé Almeyda N° 3143"],
        "fuentes": [
            "https://www.registrocivil.cl/principal/paginas-frecuentes/nuestras-oficinas"
        ],
    },
    {
        "id": "E-02",
        "categoria": "frecuente",
        "descripcion": "chileatiende",
        "pregunta": "¿Cual es la dirección de la sucursal de pago del IPS de Ñuñoa?",
        "estado": 200,
        "contiene": [
            "Av. Irarrázaval 3670 Local B",
        ],
        "fuentes": ["https://www.ips.gob.cl/redatencion/locales-de-pago"],
    },
    {
        "id": "E-03",
        "categoria": "variante",
        "descripcion": "todo en mayusculas",
        "pregunta": "REGISTRO CIVIL ÑUÑOA",
        "estado": 200,
        "contiene": ["Dublé Almeyda N° 3143, comuna Ñuñoa, Región Metropolitana"],
        "fuentes": [
            "https://www.registrocivil.cl/principal/paginas-frecuentes/nuestras-oficinas"
        ],
    },
    {
        "id": "E-04",
        "categoria": "variante",
        "descripcion": "dirección con tilde",
        "pregunta": "¿Cual es la dirección del Registro Civil de Ñuñoa?",
        "estado": 200,
        "contiene": ["Dublé Almeyda N° 3143, comuna Ñuñoa, Región Metropolitana"],
        "fuentes": [
            "https://www.registrocivil.cl/principal/paginas-frecuentes/nuestras-oficinas"
        ],
    },
    {
        "id": "E-05",
        "categoria": "variante",
        "descripcion": "direcciones en plural",
        "pregunta": "¿Cuáles son las direcciones del Registro Civil en Ñuñoa?",
        "estado": 200,
        "contiene": [
            "La dirección del Registro Civil en Ñuñoa es Dublé Almeyda N° 3143",
        ],
        "fuentes": [
            "https://www.registrocivil.cl/principal/paginas-frecuentes/nuestras-oficinas"
        ],
    },
    {
        "id": "E-06",
        "categoria": "variante",
        "descripcion": "espacios de sobra",
        "pregunta": "   ¿Cual es la dirección del Registro Civil de Ñuñoa?   ",
        "estado": 200,
        "contiene": ["Dublé Almeyda N° 3143, comuna Ñuñoa, Región Metropolitana"],
        "fuentes": [
            "https://www.registrocivil.cl/principal/paginas-frecuentes/nuestras-oficinas"
        ],
    },
    {
        "id": "E-07",
        "categoria": "compuesta",
        "descripcion": "una pregunta sobre dos temas",
        "pregunta": "Dirección del Registro Civil en Ñuñoa y de Fonasa en Peñalolén",
        "estado": 200,
        "contiene": [
            "No tengo información suficiente y verificada para responder esto"
        ],
        "fuentes": [],
    },
    {
        "id": "E-08",
        "categoria": "fuera de alcance",
        "descripcion": "direcciones Municipalidades",
        "pregunta": "¿Cuál es la dirección de la Municipalidad de Maipú?",
        "estado": 200,
        "contiene": [
            "No tengo información suficiente y verificada para responder esto"
        ],
        "fuentes": [],
    },
    {
        "id": "E-09",
        "categoria": "fuera de alcance",
        "descripcion": "sucursales Banco Estado",
        "pregunta": "¿Cuáles son las sucursales del Banco de Estado en Macul?",
        "estado": 200,
        "contiene": [
            "No tengo información suficiente y verificada para responder esto"
        ],
        "fuentes": [],
    },
    {
        "id": "E-10",
        "categoria": "sin mezcla",
        "descripcion": "horario, sin hablar de dirección",
        "pregunta": "¿Cuál es el horario de atención del Registro Civil de Ñuñoa?",
        "estado": 200,
        "contiene": ["Lunes a Viernes 08:30 a 14:00 hrs."],
        "no_contiene": ["09:00 a 17:00 horas"],
        "fuentes": [
            "https://www.registrocivil.cl/principal/paginas-frecuentes/nuestras-oficinas"
        ],
    },
    {
        "id": "E-11",
        "categoria": "error esperado",
        "descripcion": "pregunta vacia",
        "pregunta": "",
        "estado": 422,
        "contiene": ["entrada_invalida"],
    },
    {
        "id": "E-12",
        "categoria": "error esperado",
        "descripcion": "pregunta de 600 caracteres",
        "pregunta": LARGA,
        "estado": 422,
        "contiene": ["at most 500 characters"],
    },
]
