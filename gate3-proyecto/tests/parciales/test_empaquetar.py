from servicio.cadena import SIN_INFORMACION, empaquetar
from servicio.contratos import exigir

# ==============================================================================
# 1. COMPORTAMIENTO: ¿Hace lo que promete con una entrada normal?
# ==============================================================================


def test_comportamiento_empaquetar_devuelve_texto_y_fuentes_distintas_en_orden():
    fragmentos = [
        {
            "fuente": "https://www.registrocivil.cl/principal/paginas-frecuentes/nuestras-oficinas",
            "texto": "Oficina Registro Civil Ñuñoa.",
        },
        {
            "fuente": "https://www.ips.gob.cl/redatencion/locales-de-pago",
            "texto": "Sucursal pago ChileAtiende Ñuñoa.",
        },
    ]

    assert empaquetar("Respuesta consolidada", fragmentos) == (
        "Respuesta consolidada",
        [
            "https://www.registrocivil.cl/principal/paginas-frecuentes/nuestras-oficinas",
            "https://www.ips.gob.cl/redatencion/locales-de-pago",
        ],
    )


def test_comportamiento_empaquetar_no_duplica_fuentes_repetidas():
    fragmentos = [
        {
            "fuente": "https://www.registrocivil.cl/principal/paginas-frecuentes/nuestras-oficinas",
            "texto": "Oficina Registro Civil Ñuñoa.",
        },
        {
            "fuente": "https://www.registrocivil.cl/principal/paginas-frecuentes/nuestras-oficinas",
            "texto": "Oficina Registro Civil Providencia.",
        },
    ]

    assert empaquetar("Texto de prueba", fragmentos) == (
        "Texto de prueba",
        ["https://www.registrocivil.cl/principal/paginas-frecuentes/nuestras-oficinas"],
    )


# ==============================================================================
# 2. CASO LÍMITE: ¿Qué hace en el borde (sin fragmentos o texto vacío)?
# ==============================================================================


def test_limite_empaquetar_sin_fragmentos_devuelve_lista_vacia():
    assert empaquetar(SIN_INFORMACION, []) == (SIN_INFORMACION, [])


def test_limite_empaquetar_con_texto_vacio_conserva_texto_y_fuentes():
    fragmentos = [
        {
            "fuente": "https://www.ips.gob.cl/redatencion/locales-de-pago",
            "texto": "Sucursal pago ChileAtiende Providencia.",
        }
    ]

    assert empaquetar("", fragmentos) == (
        "",
        ["https://www.ips.gob.cl/redatencion/locales-de-pago"],
    )


# ==============================================================================
# 3. CONTRATO: ¿Entrega la forma que espera el siguiente componente?
# ==============================================================================


def test_contrato_empaquetar_entrega_tupla_str_y_lista_str_sin_duplicados_ni_texto():
    fragmentos = [
        {
            "fuente": "https://www.registrocivil.cl/principal/paginas-frecuentes/nuestras-oficinas",
            "texto": "CONTENIDO_DEL_FRAGMENTO_1",
        },
        {
            "fuente": "https://www.registrocivil.cl/principal/paginas-frecuentes/nuestras-oficinas",
            "texto": "CONTENIDO_DEL_FRAGMENTO_2",
        },
    ]

    resultado = empaquetar("Respuesta final", fragmentos)
    exigir(tuple[str, list[str]], resultado, "empaquetar")

    _, fuentes = resultado
    assert len(fuentes) == len(set(fuentes))
    assert "CONTENIDO_DEL_FRAGMENTO_1" not in fuentes
    assert "CONTENIDO_DEL_FRAGMENTO_2" not in fuentes
