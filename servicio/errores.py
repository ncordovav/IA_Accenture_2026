"""Excepciones del dominio y manejadores de error para FastAPI."""

from fastapi import FastAPI, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException
import logging



class ErrorConfiguracionServicio(RuntimeError):
    """Falta configuración obligatoria (por ejemplo, clave de API)."""


class ErrorIndiceVectorial(RuntimeError):
    """Fallo al inicializar, leer o consultar el índice vectorial."""


def registrar_manejadores_errores(app: FastAPI) -> None:

    @app.exception_handler(ErrorConfiguracionServicio)
    async def manejar_error_configuracion(
        request: Request, exc: ErrorConfiguracionServicio
    ) -> JSONResponse:
        return JSONResponse(
            status_code=500,
            content={
                "detalle": str(exc),
                "codigo": "error_configuracion",
            },
        )

    @app.exception_handler(ErrorIndiceVectorial)
    async def manejar_error_indice(
        request: Request, exc: ErrorIndiceVectorial
    ) -> JSONResponse:
        return JSONResponse(
            status_code=503,
            content={
                "detalle": str(exc),
                "codigo": "error_indice",
            },
        )

    @app.exception_handler(RequestValidationError)
    async def manejar_error_validacion(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=422,
            content=jsonable_encoder(
                {
                    "detalle": exc.errors(),
                    "codigo": "entrada_invalida",
                }
            ),
        )

    @app.exception_handler(StarletteHTTPException)
    async def manejar_error_http(
        request: Request, exc: StarletteHTTPException
    ) -> JSONResponse:

        if exc.status_code == 404:
            codigo = "no_encontrado"
        elif exc.status_code == 405:
            codigo = "metodo_no_permitido"
        else:
            codigo = "error_http"

        return JSONResponse(
            status_code=exc.status_code,
            content={
                "detalle": exc.detail,
                "codigo": codigo,
            },
            headers=exc.headers,
        )



from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

logger = logging.getLogger("servicio")
CODIGOS = {404: "no_encontrado", 405: "metodo_no_permitido"}


def error(estado, codigo, mensaje, **extra):
    contenido = {"codigo": codigo, "mensaje": mensaje, **extra}
    return JSONResponse(status_code=estado, content=contenido)


async def entrada_invalida(request, exc):
    campos = []
    for e in exc.errors():
        partes = [p for p in e["loc"][1:] if isinstance(p, str)]
        campos.append(
            {
                "campo": ".".join(partes) or "cuerpo",
                "problema": e["msg"],
            }
        )
    return error(
        422,
        "entrada_invalida",
        "La peticion no cumple el formato esperado.",
        campos=campos,
    )


async def error_http(request, exc):
    codigo = CODIGOS.get(exc.status_code, f"http_{exc.status_code}")
    return error(exc.status_code, codigo, str(exc.detail))


async def error_interno(request, exc):
    logger.error(
        "error interno en %s %s: %s",
        request.method,
        request.url.path,
        type(exc).__name__,
    )
    return error(500, "error_interno", "Ocurrio un error inesperado.")


def registrar(app):
    app.add_exception_handler(RequestValidationError, entrada_invalida)
    app.add_exception_handler(StarletteHTTPException, error_http)
    app.add_exception_handler(Exception, error_interno)
