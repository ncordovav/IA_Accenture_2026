from servicio.cadena import recuperar
from servicio.contratos import Fragmento, exigir

# ==============================================================================
# 1. COMPORTAMIENTO: ¿Hace lo que promete con una entrada normal?
# ==============================================================================


def test_comportamiento_registro_civil_nunoa_trae_su_fragmento():
    fragmentos = recuperar("¿Cuál es la dirección del Registro Civil de Ñuñoa?")
    assert [f["texto"] for f in fragmentos] == [
        "Oficina Registro Civil Ñuñoa. Dirección: Dublé Almeyda N° 3143, comuna Ñuñoa, "
        "Región Metropolitana. Horario: Lunes a Viernes 08:30 a 14:00 hrs. "
        "Más información: https://www.registrocivil.cl/principal/paginas-frecuentes/nuestras-oficinas"
    ]


def test_comportamiento_chileatiende_nunoa_trae_su_fragmento():
    fragmentos = recuperar(
        "¿Cuál es la dirección de la sucursal de pagos de ChileAtiende en Ñuñoa?"
    )
    assert [f["texto"] for f in fragmentos] == [
        "Sucursal pago ChileAtiende IPS Ñuñoa. Entidad pagadora: Caja Los Héroes. "
        "Dirección: Avenida Irarrázaval N° 3670 Local B, comuna Ñuñoa. "
        "Horario de atención: De 09:00 a 17:00 horas."
    ]


def test_comportamiento_registro_civil_providencia_trae_su_fragmento():
    fragmentos = recuperar("¿Cuál es la dirección del Registro Civil de Providencia?")
    assert [f["texto"] for f in fragmentos] == [
        "Oficina Registro Civil Providencia. Dirección: Andrés Bello N° 1963, comuna Providencia,"
        "Región Metropolitana. Horario: Lunes a Viernes 08:30 a 14:00 hrs. "
        "Más información: https://www.registrocivil.cl/principal/paginas-frecuentes/nuestras-oficinas"
    ]


def test_comportamiento_chileatiende_providencia_trae_su_fragmento():
    fragmentos = recuperar(
        "¿Cuál es la dirección de la sucursal de pagos de ChileAtiende en Providencia?"
    )
    assert [f["texto"] for f in fragmentos] == [
        "Sucursal pago ChileAtiende IPS Providencia. Entidad pagadora: Caja Los Héroes. "
        "Dirección: General Holley N° 2395, comuna Providencia. "
        "Horario de atención: De 09:00 a 17:00 horas."
    ]


def test_comportamiento_respaldo_palabra_clave_sin_servicio_ni_comuna():
    fragmentos = recuperar("¿Dónde queda la oficina?")
    assert [f["texto"] for f in fragmentos] == [
        "Oficina Registro Civil Ñuñoa. Dirección: Dublé Almeyda N° 3143, comuna Ñuñoa, "
        "Región Metropolitana. Horario: Lunes a Viernes 08:30 a 14:00 hrs. "
        "Más información: https://www.registrocivil.cl/principal/paginas-frecuentes/nuestras-oficinas",
        "Oficina Registro Civil Providencia. Dirección: Andrés Bello N° 1963, comuna Providencia,"
        "Región Metropolitana. Horario: Lunes a Viernes 08:30 a 14:00 hrs. "
        "Más información: https://www.registrocivil.cl/principal/paginas-frecuentes/nuestras-oficinas",
    ]


# ==============================================================================
# 2. CASO LÍMITE: ¿Qué hace en el borde (vacía, desconocida o mal escrita)?
# ==============================================================================


def test_limite_entrada_vacia_o_espacios_devuelve_lista_vacia():
    assert recuperar("") == []
    assert recuperar("   \t\n  ") == []


def test_limite_pregunta_fuera_del_manual_devuelve_lista_vacia():
    assert recuperar("¿Cuál es la dirección de la Municipalidad de Maipú?") == []


def test_limite_identificador_mal_escrito_no_se_autocorrige():
    assert recuperar("Rejistro Sivil de Maipuu") == []
    assert recuperar("Chilatiende de Maipuu") == []


def test_limite_no_distingue_mayusculas_ni_tildes():
    esperado = recuperar("registro civil ñuñoa")
    assert esperado != []
    assert recuperar("REGISTRO CIVIL NUNOA") == esperado


def test_limite_k_cero_devuelve_lista_vacia():
    assert recuperar("Registro Civil Ñuñoa", k=0) == []


# ==============================================================================
# 3. CONTRATO: ¿Entrega la forma que espera el siguiente componente?
# ==============================================================================


def test_contrato_cada_fragmento_tiene_solo_fuente_y_texto_como_str():
    preguntas = (
        "registro civil Ñuñoa",
        "registro civil Providencia",
        "chileatiende Ñuñoa",
        "chileatiende Providencia",
        "¿Dónde queda la oficina?",
    )
    for pregunta in preguntas:
        fragmentos = recuperar(pregunta)
        exigir(list[Fragmento], fragmentos, "recuperar")
        for fragmento in fragmentos:
            assert set(fragmento) == {"fuente", "texto"}
            assert "palabras" not in fragmento
            assert all(isinstance(v, str) for v in fragmento.values())
