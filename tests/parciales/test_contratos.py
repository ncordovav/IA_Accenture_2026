import pytest

from servicio import cadena
from servicio.contratos import ContratoIncumplido, Fragmento, exigir


class ModeloQueDevuelveUnObjeto:
    def generar(self, prompt):
        return {"respuesta": "Tienes 30 dias."}


def test_un_fragmento_correcto_cumple_el_contrato():
    fragmentos = [
        {
            "fuente": "https://www.registrocivil.cl/principal/paginas-frecuentes/nuestras-oficinas",
            "texto": "Oficina Registro Civil Ñuñoa. Dirección: Dublé Almeyda N° 3143.",
        }
    ]
    exigir(list[Fragmento], fragmentos, "recuperar")


def test_un_campo_con_otro_nombre_nombra_al_componente():
    fragmentos = [
        {
            "fuente": "https://www.registrocivil.cl/principal/paginas-frecuentes/nuestras-oficinas",
            "contenido": "Oficina Registro Civil Ñuñoa.",
        }
    ]
    with pytest.raises(ContratoIncumplido) as error:
        exigir(list[Fragmento], fragmentos, "recuperar")
    mensaje = str(error.value)
    assert mensaje.startswith("recuperar no cumple su contrato")
    assert "0.texto: Field required" in mensaje
    assert "0.contenido: Extra inputs are not permitted" in mensaje


def test_el_mensaje_no_incluye_el_contenido_recibido():
    fragmentos = [
        {
            "fuente": "https://www.registrocivil.cl/principal/paginas-frecuentes/nuestras-oficinas",
            "contenido": "SECRETO",
        }
    ]
    with pytest.raises(ContratoIncumplido) as error:
        exigir(list[Fragmento], fragmentos, "recuperar")
    assert "SECRETO" not in str(error.value)


def test_la_cadena_rechaza_un_recuperador_con_otro_contrato(monkeypatch):
    monkeypatch.setattr(cadena, "recuperar", lambda pregunta: [{"contenido": "x"}])
    with pytest.raises(ContratoIncumplido) as error:
        cadena.ejecutar("¿Cuál es la dirección del Registro Civil de Ñuñoa?")
    assert "recuperar" in str(error.value)


def test_la_cadena_rechaza_un_modelo_que_devuelve_un_objeto():
    modelo = ModeloQueDevuelveUnObjeto()
    with pytest.raises(ContratoIncumplido) as error:
        cadena.ejecutar(
            "¿Cuál es la dirección del Registro Civil de Ñuñoa?",
            modelo=modelo,
        )
    assert "generar" in str(error.value)
