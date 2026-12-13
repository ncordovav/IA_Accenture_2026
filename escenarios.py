LARGA = "a" * 600

ESCENARIOS = [
    {
        "id": "E-01",
        "categoria": "frecuente",
        "descripcion": "registro civil",
        "pregunta": "Cual es la direccion del Registro Civil de Ñuñoa?",
        "estado": 200,
        "contiene": ["Dublé Almeyda N° 3143, comuna Ñuñoa, Región Metropolitana"],
        "fuentes": [
            "https://www.registrocivil.cl/principal/paginas-frecuentes/nuestras-oficinas"
        ],
    },
    {
        "id": "E-02",
        "categoria": "frecuente",
        "descripcion": "chileatiende",
        "pregunta": "¿Cual es la dirección de ChileAtiende de Ñuñoa?",
        "estado": 200,
        "contiene": [
            "Avenida Irarrázaval N° 3670 Local B (Av. Irarrázaval 3670 Local B), comuna Ñuñoa, Región Metropolitana",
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
        "pregunta": "¿Cuáles son las direcciones del Registro Civil en Ñuñoa y Providencia?",
        "estado": 200,
        "contiene": [
            "Dublé Almeyda N° 3143, comuna Ñuñoa, Región Metropolitana",
            "Andrés Bello N° 1963, comuna Providencia, Región Metropolitana",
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
        "pregunta": "Dirección del Registro Civil y Chileatiende sucursal de pago en Ñuñoa?",
        "estado": 200,
        "contiene": ["Dublé Almeyda N° 3143", "Avenida Irarrázaval N° 3670 Local B"],
        "fuentes": [
            "https://www.registrocivil.cl/principal/paginas-frecuentes/nuestras-oficinas",
            "https://www.ips.gob.cl/redatencion/locales-de-pago",
        ],
    },
    {
        "id": "E-08",
        "categoria": "fuera de alcance",
        "descripcion": "tema que el manual no cubre",
        "pregunta": "¿Cuál es la dirección de la Municipalidad de Maipú?",
        "estado": 200,
        "contiene": ["No encuentro esa informacion"],
        "fuentes": [],
    },
    {
        "id": "E-09",
        "categoria": "fuera de alcance",
        "descripcion": "recorridos micro",
        "pregunta": "¿Qué recorrido de micro me sirve?",
        "estado": 200,
        "contiene": ["No encuentro esa informacion"],
        "fuentes": [],
    },
    {
        "id": "E-10",
        "categoria": "sin mezcla",
        "descripcion": "horario, sin hablar de dirección",
        "pregunta": "¿Cuál es el hoario de atención del Registro Civil de Ñuñoa?",
        "estado": 200,
        "contiene": ["Horario de atención: De 09:00 a 17:00 horas."],
        "no_contiene": ["Horario de atención: De 09:00 a 17:00 horas"],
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
