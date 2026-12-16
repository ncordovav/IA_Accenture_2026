import os


class ConfiguracionIncompleta(Exception):
    """Falta una variable de entorno obligatoria."""


def entorno():
    """Dato de configuracion: no es secreto, tiene valor por omision."""
    return os.environ.get("ENTORNO", "desarrollo")


def modelo_configurado():
    return bool(os.environ.get("GEMINI_API_KEY"))


def clave_modelo():
    """Devuelve la clave solo cuando se necesita, nunca al importar."""
    clave = os.environ.get("GEMINI_API_KEY")
    if not clave:
        raise ConfiguracionIncompleta("Falta la variable de entorno GEMINI_API_KEY.")
    return clave


def modelo_pedido():
    """Que modelo se quiere usar: "simulado" (por omision) o "real"."""
    return os.environ.get("MODELO", "simulado")


def respaldo_permitido():
    """El respaldo solo se activa si alguien lo permite a proposito."""
    return os.environ.get("PERMITIR_RESPALDO", "0") == "1"
