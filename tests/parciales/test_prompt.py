from servicio.cadena import construir_prompt


def test_prompt_incluye_pregunta_y_contexto():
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
    pregunta = "¿Cuál es la dirección de la Oficina Registro Civil Ñuñoa?"
    prompt = construir_prompt(pregunta, fragmentos)

    assert isinstance(prompt, str)
    assert pregunta in prompt
    assert (
        "Oficina Registro Civil Ñuñoa. Dirección: Dublé Almeyda N° 3143, comuna Ñuñoa, Región Metropolitana."
        in prompt
    )


def test_prompt_varios_fragmentos_por_lineas():
    texto_1 = (
        "Oficina Registro Civil Ñuñoa. Dirección: Dublé Almeyda N° 3143, comuna Ñuñoa, "
        "Región Metropolitana. Horario: Lunes a Viernes 08:30 a 14:00 hrs. "
        "Más información: https://www.registrocivil.cl/principal/paginas-frecuentes/nuestras-oficinas"
    )
    texto_2 = (
        "Sucursal pago ChileAtiende Ñuñoa. Entidad pagadora: Caja Los Héroes. "
        "Dirección: Avenida Irarrázaval N° 3670 Local B, comuna Ñuñoa. "
        "Horario de atención: De 09:00 a 17:00 horas."
    )
    fragmentos = [
        {
            "fuente": "https://www.registrocivil.cl/principal/paginas-frecuentes/nuestras-oficinas",
            "texto": texto_1,
        },
        {
            "fuente": "https://www.ips.gob.cl/redatencion/locales-de-pago",
            "texto": texto_2,
        },
    ]
    prompt = construir_prompt("¿Registro Civil y pagos ChileAtiende Ñuñoa?", fragmentos)

    assert isinstance(prompt, str)
    lineas_contexto = [ln for ln in prompt.splitlines() if ln.startswith("- ")]
    assert len(lineas_contexto) == 2
    assert lineas_contexto[0] == f"- {texto_1}"
    assert lineas_contexto[1] == f"- {texto_2}"


def test_prompt_con_contexto_vacio():
    pregunta = "¿Dónde queda la Municipalidad de Maipú?"
    prompt = construir_prompt(pregunta, [])

    assert isinstance(prompt, str)
    assert pregunta in prompt
    assert "Contexto:" in prompt
    assert not any(ln.startswith("- ") for ln in prompt.splitlines())