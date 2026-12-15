from servicio.cadena import construir_prompt, ejecutar, recuperar


class ModeloEspia:
    """Guarda el prompt que recibe y devuelve una respuesta fija."""

    def __init__(self):
        self.prompts = []

    def generar(self, prompt):
        self.prompts.append(prompt)
        return "respuesta fija"


def test_recuperar_y_construir_prompt_se_entienden():
    pregunta = "¿Cuál es la dirección del Registro Civil de Ñuñoa?"
    prompt = construir_prompt(pregunta, recuperar(pregunta))
    assert (
        "Oficina Registro Civil Ñuñoa. Dirección: Dublé Almeyda N° 3143, comuna Ñuñoa, "
        "Región Metropolitana. Horario: Lunes a Viernes 08:30 a 14:00 hrs. "
        "Más información: https://www.registrocivil.cl/principal/paginas-frecuentes/nuestras-oficinas"
    ) in prompt


def test_el_modelo_recibe_el_contexto_recuperado():
    espia = ModeloEspia()
    ejecutar(
        "¿Cuál es la dirección de la sucursal de pagos de ChileAtiende en Ñuñoa?",
        modelo=espia,
    )
    assert (
        "Sucursal pago ChileAtiende IPS Ñuñoa. Entidad pagadora: Caja Los Héroes. "
        "Dirección: Avenida Irarrázaval N° 3670 Local B, comuna Ñuñoa. "
        "Horario de atención: De 09:00 a 17:00 horas."
    ) in espia.prompts[0]


def test_cadena_completa_con_el_modelo_simulado():
    texto, fuentes = ejecutar("¿Cuál es la dirección del Registro Civil de Ñuñoa?")
    assert texto == (
        "Oficina Registro Civil Ñuñoa. Dirección: Dublé Almeyda N° 3143, comuna Ñuñoa, "
        "Región Metropolitana. Horario: Lunes a Viernes 08:30 a 14:00 hrs. "
        "Más información: https://www.registrocivil.cl/principal/paginas-frecuentes/nuestras-oficinas"
    )
    assert fuentes == [
        "https://www.registrocivil.cl/principal/paginas-frecuentes/nuestras-oficinas"
    ]
