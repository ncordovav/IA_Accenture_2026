from servicio.cadena import construir_prompt
from servicio.contratos import exigir

# ==============================================================================
# 1. COMPORTAMIENTO: ¿Hace lo que promete con una entrada normal?
# ==============================================================================


def test_comportamiento_prompt_con_un_fragmento_arma_el_texto_exacto():
    texto = (
        "Oficina Registro Civil Ñuñoa. Dirección: Dublé Almeyda N° 3143, comuna Ñuñoa, "
        "Región Metropolitana. Horario: Lunes a Viernes 08:30 a 14:00 hrs. "
        "Más información: https://www.registrocivil.cl/principal/paginas-frecuentes/nuestras-oficinas"
    )
    fragmentos = [
        {
            "fuente": "https://www.registrocivil.cl/principal/paginas-frecuentes/nuestras-oficinas",
            "texto": texto,
        }
    ]
    pregunta = "¿Cuál es la dirección de la Oficina Registro Civil Ñuñoa?"

    assert construir_prompt(pregunta, fragmentos) == (
        "Responde solo con el contexto. Si no alcanza, dilo. "
        "Incluye todos los servicios encontrados que sean pertinentes a la pregunta; "
        "no omitas resultados relevantes aunque pertenezcan a servicios distintos.\n"
        f"Contexto:\n- {texto}\n"
        f"Pregunta: {pregunta}"
    )


def test_comportamiento_prompt_varios_fragmentos_por_lineas():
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
    pregunta = "¿Registro Civil y pagos ChileAtiende Ñuñoa?"

    assert construir_prompt(pregunta, fragmentos) == (
        "Responde solo con el contexto. Si no alcanza, dilo. "
        "Incluye todos los servicios encontrados que sean pertinentes a la pregunta; "
        "no omitas resultados relevantes aunque pertenezcan a servicios distintos.\n"
        f"Contexto:\n- {texto_1}\n- {texto_2}\n"
        f"Pregunta: {pregunta}"
    )


# ==============================================================================
# 2. CASO LÍMITE: ¿Qué hace en el borde (contexto vacío o pregunta vacía)?
# ==============================================================================


def test_limite_prompt_con_contexto_vacio():
    pregunta = "¿Dónde queda la Municipalidad de Maipú?"

    assert construir_prompt(pregunta, []) == (
        "Responde solo con el contexto. Si no alcanza, dilo. "
        "Incluye todos los servicios encontrados que sean pertinentes a la pregunta; "
        "no omitas resultados relevantes aunque pertenezcan a servicios distintos.\n"
        "Contexto:\n\n"
        f"Pregunta: {pregunta}"
    )


def test_limite_prompt_con_pregunta_vacia():
    fragmentos = [
        {
            "fuente": "https://www.ips.gob.cl/redatencion/locales-de-pago",
            "texto": "Sucursal pago ChileAtiende Ñuñoa.",
        }
    ]

    assert construir_prompt("", fragmentos) == (
        "Responde solo con el contexto. Si no alcanza, dilo. "
        "Incluye todos los servicios encontrados que sean pertinentes a la pregunta; "
        "no omitas resultados relevantes aunque pertenezcan a servicios distintos.\n"
        "Contexto:\n- Sucursal pago ChileAtiende Ñuñoa.\n"
        "Pregunta: "
    )


# ==============================================================================
# 3. CONTRATO: ¿Entrega la forma que espera el siguiente componente?
# ==============================================================================


def test_contrato_prompt_es_str_con_secciones_y_sin_filtrar_fuente():
    fragmentos = [
        {
            "fuente": "https://www.ips.gob.cl/redatencion/locales-de-pago",
            "texto": "Sucursal pago ChileAtiende Ñuñoa.",
        }
    ]
    prompt = construir_prompt("¿Horario ChileAtiende Ñuñoa?", fragmentos)

    exigir(str, prompt, "construir_prompt")
    assert "Contexto:\n" in prompt
    assert "\nPregunta:" in prompt
    # La fuente pertenece a empaquetar(), no debe inyectarse desde el campo 'fuente' al prompt
    assert "https://www.ips.gob.cl/redatencion/locales-de-pago" not in prompt
