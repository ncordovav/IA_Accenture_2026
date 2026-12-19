import pytest
from fastapi.testclient import TestClient

from casos import CASOS, ejecutar_caso
from servicio.main import app

cliente = TestClient(app, raise_server_exceptions=False)


@pytest.mark.parametrize("caso", CASOS, ids=[c["id"] for c in CASOS])
def test_caso(caso):
	ok, estado, cuerpo = ejecutar_caso(cliente, caso)
	assert ok, (
    	f"{caso['id']}: esperado {caso['estado']} con "
    	f"{caso['contiene']!r}, obtenido {estado}: {cuerpo[:80]}"
	)


def test_consulta_respeta_orden_de_pares_servicio_comuna():
	r = cliente.post(
		"/consultas",
		json={"pregunta": "fonasa macul y registro providencia"},
	)

	assert r.status_code == 200
	respuesta = r.json()["respuesta"]
	assert respuesta.index("No se encontró una sucursal Fonasa") < respuesta.index(
		"Oficina Registro Civil Providencia"
	)


@pytest.mark.parametrize(
	("pregunta", "mensaje"),
	[
		(
			"Registro Civil",
			"Debes indicar una comuna para consultar este servicio.",
		),
		(
			"Ñuñoa",
			"Debes indicar un servicio para consultar esta comuna.",
		),
		(
			"Fonasa Maipu",
			"No tengo información suficiente y verificada para responder esto.",
		),
		(
			"Registro Civil Maipu",
			"No tengo información suficiente y verificada para responder esto.",
		),
	],
)
def test_consulta_incompleta_pide_el_dato_faltante(pregunta, mensaje):
	r = cliente.post("/consultas", json={"pregunta": pregunta})

	assert r.status_code == 200
	assert r.json()["respuesta"] == mensaje
