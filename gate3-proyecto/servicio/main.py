"""Punto de entrada FastAPI para el servicio RAG."""

from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, HTTPException, Path
from dotenv import load_dotenv
from fastapi.responses import FileResponse, HTMLResponse

from servicio import config, logica
from servicio.errores import registrar, registrar_manejadores_errores
from servicio.esquemas import Consulta, Respuesta, ErrorRespuesta
from servicio.logica import cargar_indice, responder

from typing import Annotated

load_dotenv()


def mapa_habilitado() -> bool:
    """El mapa solo se expone en modo real y con una API key configurada."""
    return config.modelo_pedido().strip().lower() == "real" and logica.tiene_api_key()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Prepara el índice y el mapa al iniciar la API."""
    documentos = None
    if mapa_habilitado():
        documentos = logica.preparar_datos_y_mapa()

    vectorstore, estado_indice = cargar_indice(documentos=documentos)
    app.state.vectorstore = vectorstore
    app.state.estado_indice = estado_indice
    yield


app = FastAPI(
    title="Servicio RAG",
    version="0.1.0",
    description="Responde consultas sobre servicios públicos en comunas de la Región Metropolitana con sus fuentes.",
    lifespan=lifespan,
)
registrar_manejadores_errores(app)


@app.get("/salud", tags=["sistema"], summary="Comprobar el servicio")
def salud():
    return {
        "estado": "ok",
        "entorno": config.entorno(),
        "modelo_configurado": "real" if logica.tiene_api_key() else "simulado",
        "mapa_disponible": bool(
            mapa_habilitado()
            and logica.MAPA_SALIDA.exists()
            and logica.MAPA_VISTA.exists()
        ),
    }
    # **datos


@app.get("/mapa", tags=["sistema"], summary="Descargar el mapa interactivo")
def descargar_mapa():
    if not mapa_habilitado():
        raise HTTPException(
            status_code=404,
            detail="El mapa requiere MODELO=real y una API key configurada.",
        )

    if not logica.MAPA_SALIDA.exists():
        raise HTTPException(
            status_code=404,
            detail="El mapa todavía no está disponible.",
        )

    return FileResponse(
        path=logica.MAPA_SALIDA,
        media_type="text/html",
        filename="mapa_oficinas_interactivo.html",
    )


@app.get("/mapa/vista", response_class=HTMLResponse, tags=["sistema"])
def visualizar_mapa():
    if not mapa_habilitado():
        raise HTTPException(
            status_code=404,
            detail="El mapa requiere MODELO=real y una API key configurada.",
        )

    if not logica.MAPA_VISTA.exists():
        raise HTTPException(
            status_code=404,
            detail="El mapa todavía no está disponible.",
        )

    return HTMLResponse(
        content=logica.MAPA_VISTA.read_text(encoding="utf-8"),
        media_type="text/html",
    )


@app.post(
    "/consultas",
    response_model=Respuesta,
    tags=["consultas"],
    summary="Consultar información sobre servicios públicos en la Región Metropolitana (Ñuñoa)",
)
def consultar(payload: Consulta, request: Request) -> Respuesta:

    vectorstore = getattr(request.app.state, "vectorstore", None)
    estado_indice = getattr(request.app.state, "estado_indice", None)

    if vectorstore is None or estado_indice is None:
        vectorstore = logica.RecuperadorLocal(logica.CORPUS)
        estado_indice = "modo_local_sin_api_key"

    resultado = responder(
        payload.pregunta,
        vectorstore=vectorstore,
        estado_indice=estado_indice,
    )
    return Respuesta(**resultado)


ERRORES = {
    404: {
        "model": ErrorRespuesta,
        "description": "El recurso no existe.",
    },
    422: {"model": ErrorRespuesta, "description": "Entrada invalida."},
}
