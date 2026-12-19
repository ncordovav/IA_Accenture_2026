import pytest
from servicio import respaldo
from servicio.respaldo import (
    ModeloRespaldo,
    ModeloReal,
    ModeloNoDisponible,
    elegir_modelo,
)
from servicio.cadena import (
    ModeloSimulado,
    SIN_INFORMACION,
    construir_prompt,
)

import pytest

PROMPT = construir_prompt(
    "consulta de prueba",
    [{"fuente": "manual", "texto": "contexto de prueba"}],
)

VACIO = construir_prompt("consulta sin contexto", [])


# --- Eleccion del modelo ---


def test_por_omision_atiende_el_modelo_simulado():
    assert elegir_modelo().nombre == "simulado"


def test_modelo_real_sin_clave_y_sin_permiso_falla_a_la_vista(
    monkeypatch,
):
    monkeypatch.setenv("MODELO", "real")
    with pytest.raises(ModeloNoDisponible) as error:
        elegir_modelo()
    assert "GEMINI_API_KEY" in str(error.value)


def test_el_respaldo_solo_entra_si_alguien_lo_permite(monkeypatch):
    monkeypatch.setenv("MODELO", "real")
    monkeypatch.setenv("PERMITIR_RESPALDO", "1")
    assert elegir_modelo().nombre == "respaldo"


def test_permitir_el_respaldo_no_afecta_si_no_se_pide_el_real(
    monkeypatch,
):
    monkeypatch.setenv("PERMITIR_RESPALDO", "1")
    assert elegir_modelo().nombre == "simulado"


def test_con_clave_pero_sin_cliente_integrado_sigue_sin_estar_listo(
    monkeypatch,
):
    monkeypatch.setenv("MODELO", "real")
    monkeypatch.setenv("GEMINI_API_KEY", "clave-de-prueba")
    with pytest.raises(ModeloNoDisponible) as error:
        elegir_modelo()
    assert "cliente" in str(error.value)
    assert "clave-de-prueba" not in str(error.value)


def test_con_cliente_integrado_y_clave_atiende_el_real(monkeypatch):
    monkeypatch.setenv("MODELO", "real")
    monkeypatch.setenv("GEMINI_API_KEY", "clave-de-prueba")
    monkeypatch.setattr(respaldo, "CLIENTE_INTEGRADO", True)
    assert elegir_modelo().nombre == "real"


def implementaciones():
    return [
        pytest.param(ModeloSimulado, id="simulado"),
        pytest.param(ModeloRespaldo, id="respaldo"),
        pytest.param(ModeloReal, id="real"),
    ]


@pytest.fixture
def modelo(request):
    clase = request.param
    if clase is ModeloReal:
        motivo = ModeloReal.motivo_no_disponible()
        if motivo:
            pytest.skip(f"modelo real no disponible: {motivo}")
    return clase()


@pytest.mark.parametrize("modelo", implementaciones(), indirect=True)
def test_contrato_devuelve_un_texto(modelo):
    assert isinstance(modelo.generar(PROMPT), str)


@pytest.mark.parametrize("modelo", implementaciones(), indirect=True)
def test_contrato_sin_contexto_dice_que_no_sabe(modelo):
    assert modelo.generar(VACIO) == SIN_INFORMACION


@pytest.mark.parametrize("modelo", implementaciones(), indirect=True)
def test_contrato_tiene_un_nombre_que_se_puede_mostrar(modelo):
    assert modelo.nombre in {"simulado", "respaldo", "real"}
