"""Punto de entrada FastAPI para el servicio RAG."""

from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, HTTPException, Path

from servicio import config, logica
from servicio.errores import registrar, registrar_manejadores_errores
from servicio.esquemas import Consulta, Respuesta, ErrorRespuesta
from servicio.logica import cargar_indice, responder


from typing import Annotated


@asynccontextmanager
async def lifespan(app: FastAPI):
    vectorstore, estado_indice = cargar_indice()
    app.state.vectorstore = vectorstore
    app.state.estado_indice = estado_indice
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
    return {
        "estado": "ok",
        "entorno": config.entorno(),
        "modelo": modelo,
    }


@app.post(
    "/consultas",
    response_model=Respuesta,
    tags=["consultas"],
    summary="Consultar información sobre servicios públicos en la Región Metropolitana (Ñuñoa)",
)
def consultar(payload: Consulta, request: Request) -> Respuesta:
    resultado = responder(
        payload.pregunta,
        request.app.state.vectorstore,
        request.app.state.estado_indice,
    )
    return Respuesta(**resultado)


"""
@app.get("/consultas")
async def obtener_consultas(): ...
"""

ERRORES = {
    404: {
        "model": ErrorRespuesta,
        "description": "El recurso no existe.",
    },
    422: {"model": ErrorRespuesta, "description": "Entrada invalida."},
}
