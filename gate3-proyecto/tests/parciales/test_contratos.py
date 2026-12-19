import pytest

from servicio import cadena
from servicio.contratos import ContratoIncumplido, Fragmento, exigir


class ModeloQueDevuelveUnObjeto:
    def generar(self, prompt):
        return {"respuesta": "Oficina Registro Civil Ñuñoa."}


# ==============================================================================
# 1. COMPORTAMIENTO: ¿Hace lo que promete con una entrada normal?
# ==============================================================================


def test_comportamiento_exigir_acepta_fragmento_valido_sin_lanzar_error():
    fragmentos = [
        {
            "fuente": "https://www.registrocivil.cl/principal/paginas-frecuentes/nuestras-oficinas",
            "texto": "Oficina Registro Civil Ñuñoa. Dirección: Dublé Almeyda N° 3143.",
        }
    ]
    assert exigir(list[Fragmento], fragmentos, "recuperar") is None


# ==============================================================================
# 2. CASO LÍMITE: ¿Qué hace en el borde (lista vacía o tipo raíz inválido)?
# ==============================================================================


def test_limite_exigir_acepta_lista_vacia_de_fragmentos():
    assert exigir(list[Fragmento], [], "recuperar") is None


def test_limite_exigir_con_error_en_raiz_usa_etiqueta_valor():
    with pytest.raises(ContratoIncumplido) as error:
        exigir(str, 12345, "generar")

    assert (
        str(error.value)
        == "generar no cumple su contrato: valor: Input should be a valid string"
    )


# ==============================================================================
# 3. CONTRATO: ¿Entrega la forma esperada y protege lo que nunca debe aparecer?
# ==============================================================================


def test_contrato_un_campo_con_otro_nombre_nombra_al_componente():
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


def test_contrato_el_mensaje_de_error_no_filtra_el_contenido_recibido():
    fragmentos_extra = [
        {
            "fuente": "https://www.registrocivil.cl/principal/paginas-frecuentes/nuestras-oficinas",
            "contenido": "SECRETO_EXTRA",
        }
    ]
    with pytest.raises(ContratoIncumplido) as error_extra:
        exigir(list[Fragmento], fragmentos_extra, "recuperar")
    assert "SECRETO_EXTRA" not in str(error_extra.value)

    with pytest.raises(ContratoIncumplido) as error_raiz:
        exigir(str, {"clave": "SECRETO_EN_VALOR"}, "generar")
    assert "SECRETO_EN_VALOR" not in str(error_raiz.value)


def test_contrato_la_cadena_rechaza_un_recuperador_con_otro_esquema(monkeypatch):
    monkeypatch.setattr(cadena, "recuperar", lambda pregunta: [{"contenido": "x"}])

    with pytest.raises(ContratoIncumplido) as error:
        cadena.ejecutar("¿Cuál es la dirección del Registro Civil de Ñuñoa?")

    assert "recuperar" in str(error.value)


def test_contrato_la_cadena_rechaza_un_modelo_que_devuelve_un_objeto():
    modelo = ModeloQueDevuelveUnObjeto()

    with pytest.raises(ContratoIncumplido) as error:
        cadena.ejecutar(
            "¿Cuál es la dirección del Registro Civil de Ñuñoa?",
            modelo=modelo,
        )

    assert "generar" in str(error.value)
