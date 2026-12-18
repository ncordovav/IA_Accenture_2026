"""Punto de entrada FastAPI para el servicio RAG."""

from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, HTTPException, Path

from servicio import config, logica, respaldo
from servicio.errores import registrar, registrar_manejadores_errores
from servicio.esquemas import Consulta, Respuesta, ErrorRespuesta
from servicio.logica import cargar_indice, responder
from fastapi.responses import JSONResponse


from typing import Annotated


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield


app = FastAPI(
    title="Servicio RAG",
    version="0.1.0",
    description="Responde consultas sobre servicios públicos en Ñuñoa con sus fuentes.",
    lifespan=lifespan,
)
registrar_manejadores_errores(app)


@app.get("/salud", tags=["sistema"], summary="Comprobar el servicio")
def salud():
    modelo = "configurado" if config.modelo_configurado() else "sin clave"
    datos = {"entorno": config.entorno(), "modelo": modelo}
    try:
        activo = respaldo.elegir_modelo().nombre
    except respaldo.ModeloNoDisponible as error:
        datos |= {
            "estado": "error",
            "modelo_activo": "ninguno",
            "motivo": str(error),
        }
        return JSONResponse(datos, status_code=503)
    return {"estado": "ok", "modelo_activo": activo, **datos}


@app.post(
    "/consultas",
    response_model=Respuesta,
    tags=["consultas"],
    summary="Consultar información sobre servicios públicos en la Región Metropolitana (Ñuñoa)",
)
def consultar(payload: Consulta, request: Request) -> Respuesta:

    resultado = responder(payload.pregunta)
    return Respuesta(**resultado)


ERRORES = {
    404: {
        "model": ErrorRespuesta,
        "description": "El recurso no existe.",
    },
    422: {"model": ErrorRespuesta, "description": "Entrada invalida."},
}
