from servicio.cadena import SIN_INFORMACION, empaquetar


def test_empaquetar_devuelve_texto_y_fuentes_sin_repetir():
    fragmentos = [
        {
            "fuente": "https://www.registrocivil.cl/principal/paginas-frecuentes/nuestras-oficinas",
            "texto": "Texto 1",
        },
        {
            "fuente": "https://www.ips.gob.cl/redatencion/locales-de-pago",
            "texto": "Texto 2",
        },
    ]
    texto, fuentes = empaquetar("Respuesta consolidada", fragmentos)

    assert texto == "Respuesta consolidada"
    assert isinstance(fuentes, list)
    assert all(isinstance(f, str) for f in fuentes)
    assert fuentes == [
        "https://www.registrocivil.cl/principal/paginas-frecuentes/nuestras-oficinas",
        "https://www.ips.gob.cl/redatencion/locales-de-pago",
    ]


def test_empaquetar_sin_fragmentos():
    texto, fuentes = empaquetar(SIN_INFORMACION, [])

    assert texto == SIN_INFORMACION
    assert isinstance(fuentes, list)
    assert all(isinstance(f, str) for f in fuentes)
    assert fuentes == []


from servicio.cadena import empaquetar, recuperar


def test_empaquetar_no_duplica_fuentes_mismo_servicio_varias_comunas():
    fragmentos = recuperar("registro civil", k=2)
    _, fuentes = empaquetar("texto de prueba", fragmentos)

    assert fuentes == [
        "https://www.registrocivil.cl/principal/paginas-frecuentes/nuestras-oficinas"
    ]
