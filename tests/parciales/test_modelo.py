from servicio.cadena import ModeloSimulado, SIN_INFORMACION, construir_prompt


def test_modelo_responde_con_el_contexto():
    modelo = ModeloSimulado()
    fragmentos = [
        {
            "fuente": "https://www.registrocivil.cl/principal/paginas-frecuentes/nuestras-oficinas",
            "texto": (
                "Oficina Registro Civil Ñuñoa. Dirección: Dublé Almeyda N° 3143, comuna Ñuñoa, "
                "Región Metropolitana. Horario: Lunes a Viernes 08:30 a 14:00 hrs. "
                "Más información: https://www.registrocivil.cl/principal/paginas-frecuentes/nuestras-oficinas"
            ),
        }
    ]
    prompt = construir_prompt("¿Cuál es la dirección de la Oficina Registro Civil Ñuñoa?", fragmentos)
    respuesta = modelo.generar(prompt)

    assert isinstance(respuesta, str)
    assert respuesta == (
                "Oficina Registro Civil Ñuñoa. Dirección: Dublé Almeyda N° 3143, comuna Ñuñoa, "
                "Región Metropolitana. Horario: Lunes a Viernes 08:30 a 14:00 hrs. "
                "Más información: https://www.registrocivil.cl/principal/paginas-frecuentes/nuestras-oficinas"
            )


def test_modelo_indica_que_no_sabe_sin_contexto():
    modelo = ModeloSimulado()
    prompt = construir_prompt("¿Cuál es la dirección de la Municipalidad de Maipú?", [])
    respuesta = modelo.generar(prompt)

    assert isinstance(respuesta, str)
    assert respuesta == SIN_INFORMACION
