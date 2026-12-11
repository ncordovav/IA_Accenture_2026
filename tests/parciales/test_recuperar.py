from servicio.cadena import recuperar, empaquetar, SIN_INFORMACION


def test_registro_civil_nunoa_trae_su_fragmento():
    fragmentos = recuperar("¿Cuál es la dirección del Registro Civil de Ñuñoa?")
    textos = [f["texto"] for f in fragmentos]
    assert textos == [
        "Oficina Registro Civil Ñuñoa. Dirección: Dublé Almeyda N° 3143, comuna Ñuñoa, "
        "Región Metropolitana. Horario: Lunes a Viernes 08:30 a 14:00 hrs. "
        "Más información: https://www.registrocivil.cl/principal/paginas-frecuentes/nuestras-oficinas"
    ]


def test_chileatiende_nunoa_trae_su_fragmento():
    fragmentos = recuperar(
        "¿Cuál es la dirección de la sucursal de pagos de ChileAtiende en Ñuñoa?"
    )
    assert [f["texto"] for f in fragmentos] == [
        "Sucursal pago ChileAtiende Ñuñoa. Entidad pagadora: Caja Los Héroes. "
        "Dirección: Avenida Irarrázaval N° 3670 Local B, comuna Ñuñoa. "
        "Horario de atención: De 09:00 a 17:00 horas."
    ]


def test_registro_civil_providencia_trae_su_fragmento():
    fragmentos = recuperar("¿Cuál es la dirección del Registro Civil de Providencia?")
    textos = [f["texto"] for f in fragmentos]
    assert textos == [
        "Oficina Registro Civil Providencia. Dirección: Andrés Bello N° 1963, comuna Providencia,"
        "Región Metropolitana. Horario: Lunes a Viernes 08:30 a 14:00 hrs. "
        "Más información: https://www.registrocivil.cl/principal/paginas-frecuentes/nuestras-oficinas"
    ]


def test_chileatiende_providencia_trae_su_fragmento():
    fragmentos = recuperar(
        "¿Cuál es la dirección de la sucursal de pagos de ChileAtiende en Providencia?"
    )
    assert [f["texto"] for f in fragmentos] == [
        "Sucursal pago ChileAtiende Providencia. Entidad pagadora: Caja Los Héroes. "
        "Dirección: General Holley N° 2395, comuna Providencia. "
        "Horario de atención: De 09:00 a 17:00 horas."
    ]


def test_pregunta_fuera_del_manual_no_trae_nada():
    assert recuperar("¿Cuál es la dirección de la Municipalidad de Maipú?") == []


def test_no_distingue_mayusculas():
    assert recuperar("REGISTRO CIVIL PROVIDENCIA") == recuperar(
        "registro civil providencia"
    )


def test_contrato_cada_fragmento_tiene_fuente_y_texto():
    preguntas = (
        "registro civil Ñuñoa",
        "registro civil Providencia",
        "chileatiende Ñuñoa",
        "chileatiende Providencia",
    )
    for pregunta in preguntas:
        for fragmento in recuperar(pregunta):
            assert set(fragmento) == {"fuente", "texto"}
            assert all(isinstance(v, str) for v in fragmento.values())


def test_respaldo_palabra_clave_sin_servicio_ni_comuna():
    fragmentos = recuperar("¿Dónde queda la oficina?")
    textos = [f["texto"] for f in fragmentos]
    assert textos == [
        "Oficina Registro Civil Ñuñoa. Dirección: Dublé Almeyda N° 3143, comuna Ñuñoa, "
        "Región Metropolitana. Horario: Lunes a Viernes 08:30 a 14:00 hrs. "
        "Más información: https://www.registrocivil.cl/principal/paginas-frecuentes/nuestras-oficinas",
        "Oficina Registro Civil Providencia. Dirección: Andrés Bello N° 1963, comuna Providencia,"
        "Región Metropolitana. Horario: Lunes a Viernes 08:30 a 14:00 hrs. "
        "Más información: https://www.registrocivil.cl/principal/paginas-frecuentes/nuestras-oficinas",
    ]
