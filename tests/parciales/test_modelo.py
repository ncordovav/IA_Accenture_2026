from servicio.cadena import ModeloSimulado, SIN_INFORMACION, construir_prompt
from servicio.contratos import exigir

# ==============================================================================
# 1. COMPORTAMIENTO: ¿Hace lo que promete con una entrada normal?
# ==============================================================================


def test_comportamiento_modelo_responde_con_el_contexto():
    modelo = ModeloSimulado()
    texto_esperado = (
        "Oficina Registro Civil Ñuñoa. Dirección: Dublé Almeyda N° 3143, comuna Ñuñoa, "
        "Región Metropolitana. Horario: Lunes a Viernes 08:30 a 14:00 hrs. "
        "Más información: https://www.registrocivil.cl/principal/paginas-frecuentes/nuestras-oficinas"
    )
    fragmentos = [
        {
            "fuente": "https://www.registrocivil.cl/principal/paginas-frecuentes/nuestras-oficinas",
            "texto": texto_esperado,
        }
    ]
    prompt = construir_prompt(
        "¿Cuál es la dirección de la Oficina Registro Civil Ñuñoa?",
        fragmentos,
    )

    assert modelo.generar(prompt) == texto_esperado


def test_comportamiento_modelo_devuelve_todas_las_lineas_si_hay_varias():
    modelo = ModeloSimulado()
    primera = "Oficina Registro Civil Ñuñoa. Dirección: Dublé Almeyda N° 3143."
    segunda = (
        "Sucursal pago ChileAtiende IPS Ñuñoa. Dirección: Avenida Irarrázaval N° 3670."
    )
    fragmentos = [
        {"fuente": "https://www.registrocivil.cl", "texto": primera},
        {"fuente": "https://www.ips.gob.cl", "texto": segunda},
    ]
    prompt = construir_prompt("¿Oficinas en Ñuñoa?", fragmentos)

    assert modelo.generar(prompt) == primera + "\n" + segunda


# ==============================================================================
# 2. CASO LÍMITE: ¿Qué hace en el borde (sin contexto o prompt mal formado)?
# ==============================================================================


def test_limite_modelo_indica_que_no_sabe_sin_contexto():
    modelo = ModeloSimulado()
    prompt = construir_prompt("¿Cuál es la dirección de la Municipalidad de Maipú?", [])

    assert modelo.generar(prompt) == SIN_INFORMACION


def test_limite_modelo_con_prompt_vacio_o_sin_marcadores_devuelve_sin_informacion():
    modelo = ModeloSimulado()

    assert modelo.generar("") == SIN_INFORMACION
    assert modelo.generar("Texto suelto sin formato esperado") == SIN_INFORMACION


# ==============================================================================
# 3. CONTRATO: ¿Entrega la forma que espera el siguiente componente?
# ==============================================================================


def test_contrato_modelo_siempre_devuelve_str_limpio():
    modelo = ModeloSimulado()
    prompt_con_datos = construir_prompt(
        "¿Dirección Registro Civil Ñuñoa?",
        [
            {
                "fuente": "https://www.registrocivil.cl",
                "texto": "Oficina Registro Civil Ñuñoa.",
            }
        ],
    )
    prompt_vacio = construir_prompt("¿Dirección Maipú?", [])

    for prompt in (prompt_con_datos, prompt_vacio):
        respuesta = modelo.generar(prompt)
        exigir(str, respuesta, "generar")
        assert respuesta != ""
        assert not respuesta.startswith("- ")
        assert "Contexto:" not in respuesta
        assert "Pregunta:" not in respuesta
