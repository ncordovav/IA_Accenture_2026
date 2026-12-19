"""Eleccion del modelo y su componente de respaldo.

El respaldo cumple el mismo contrato que la pieza real, se activa
solo si alguien lo permite y siempre se ve en /salud.
"""

from servicio import config
from servicio.cadena import ModeloSimulado

# Pasa a True cuando el cliente real este integrado y probado.
CLIENTE_INTEGRADO = False


class ModeloNoDisponible(Exception):
    """El modelo pedido no puede responder ahora."""


class ModeloReal:
    """La pieza real. Hoy esta incompleta: ver docs/respaldos.md."""

    nombre = "real"

    @staticmethod
    def motivo_no_disponible():
        """Devuelve por que no se puede usar, o None si se puede."""
        if not config.modelo_configurado():
            return "falta GEMINI_API_KEY"
        if not CLIENTE_INTEGRADO:
            return "el cliente de Gemini aun no esta integrado"
        return None

    def generar(self, prompt):
        motivo = self.motivo_no_disponible()
        if motivo:
            raise ModeloNoDisponible(motivo)
        raise ModeloNoDisponible("cliente real sin implementar")


class ModeloRespaldo(ModeloSimulado):
    """Reemplaza a la pieza real mientras esta incompleta."""

    nombre = "respaldo"


def elegir_modelo():
    """Devuelve el modelo que atiende ahora, o falla a la vista."""
    if config.modelo_pedido() != "real":
        return ModeloSimulado()
    motivo = ModeloReal.motivo_no_disponible()
    if motivo is None:
        return ModeloReal()
    if config.respaldo_permitido():
        return ModeloRespaldo()
    raise ModeloNoDisponible(motivo)
