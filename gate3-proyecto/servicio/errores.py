"""Excepciones del dominio y manejadores de error para FastAPI."""

import logging
from fastapi import FastAPI, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException
from servicio.contratos import ContratoIncumplido
from servicio.respaldo import ModeloNoDisponible                    

logger = logging.getLogger("servicio")

CODIGOS_HTTP = {
    404: "no_encontrado",
    405: "metodo_no_permitido",
}


class ErrorConfiguracionServicio(RuntimeError):
    """Falta configuración obligatoria (por ejemplo, clave de API)."""


class ErrorIndiceVectorial(RuntimeError):
    """Fallo al inicializar, leer o consultar el índice vectorial."""


def _respuesta_error(estado: int, codigo: str, mensaje: str, **extra) -> JSONResponse:
    contenido = {"codigo": codigo, "mensaje": mensaje, **extra}
    return JSONResponse(status_code=estado, content=contenido)


def registrar(app: FastAPI) -> None:
    """Registra todos los manejadores de excepción de dominio, HTTP y no controlados."""

    @app.exception_handler(ErrorConfiguracionServicio)
    async def manejar_error_configuracion(
        request: Request, exc: ErrorConfiguracionServicio
    ) -> JSONResponse:
        logger.error(
            "error de configuracion en %s %s: %s",
            request.method,
            request.url.path,
            str(exc),
        )
        return _respuesta_error(500, "error_configuracion", str(exc))

    @app.exception_handler(ErrorIndiceVectorial)
    async def manejar_error_indice(
        request: Request, exc: ErrorIndiceVectorial
    ) -> JSONResponse:
        logger.error(
            "error de indice vectorial en %s %s: %s",
            request.method,
            request.url.path,
            str(exc),
        )
        return _respuesta_error(503, "error_indice", str(exc))

    @app.exception_handler(RequestValidationError)
    async def manejar_error_validacion(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        campos = []
        for err in exc.errors():
            partes = [str(p) for p in err["loc"][1:] if isinstance(p, (str, int))]
            campos.append(
                {
                    "campo": ".".join(partes) or "cuerpo",
                    "problema": err["msg"],
                }
            )
        return _respuesta_error(
            422,
            "entrada_invalida",
            "La petición no cumple el formato esperado.",
            campos=campos,
            #detalle=jsonable_encoder(exc.errors()),
        )

    @app.exception_handler(StarletteHTTPException)
    async def manejar_error_http(
        request: Request, exc: StarletteHTTPException
    ) -> JSONResponse:
        codigo = CODIGOS_HTTP.get(exc.status_code, f"http_{exc.status_code}")
        respuesta = _respuesta_error(exc.status_code, codigo, str(exc.detail))
        if exc.headers:
            for clave, valor in exc.headers.items():
                respuesta.headers[clave] = valor
        return respuesta

    """Bloque 39 sección 2 hasta paso 7
    @app.exception_handler(Exception)
    async def manejar_error_interno(request: Request, exc: Exception) -> JSONResponse:
        logger.error(
            "error interno en %s %s: %s",
            request.method,
            request.url.path,
            type(exc).__name__,
        )
        return _respuesta_error(500, "error_interno", "Ocurrio un error inesperado.")
    """

    @app.exception_handler(Exception)
    async def error_interno(request, exc):
        if isinstance(exc, ContratoIncumplido):
            detalle = str(exc)
        else:
            detalle = type(exc).__name__
        logger.error(
            "error interno en %s %s: %s",
            request.method,
            request.url.path,
            detalle,
        )
        return _respuesta_error(500, "error_interno", "Ocurrio un error inesperado.")

    @app.exception_handler(ModeloNoDisponible)
    async def manejar_modelo_no_disponible(
        request: Request, exc: ModeloNoDisponible
    ) -> JSONResponse:
        logger.error(
            "modelo no disponible en %s %s: %s",
            request.method,
            request.url.path,
            str(exc),
        )
        return _respuesta_error(
            503,
            "modelo_no_disponible",
            f"El modelo no esta disponible: {exc}.",
        )


# Alias opcional si algún import antiguo aún lo referencia
registrar_manejadores_errores = registrar
