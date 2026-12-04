from fastapi import FastAPI

from servicio import logica
from servicio.esquemas import Consulta, Respuesta

app = FastAPI(
    title="Asistente de soporte",
    version="0.1.0",
    description="Responde consultas sobre servicios públicos en Ñuñoa con sus fuentes.",
)
registrar(app)


@app.get("/salud", tags=["sistema"], summary="Comprobar el servicio")
def salud():
    return {"estado": "ok"}


@app.post(
    "/consultas",
    response_model=Respuesta,
    tags=["consultas"],
    summary="Consultar información sobre servicios públicos en Ñuñoa",
)
def consultar(consulta: Consulta):
    """Devuelve la respuesta y los documentos que la respaldan."""
    texto, fuentes = logica.responder(consulta.pregunta)
    return Respuesta(respuesta=texto, fuentes=fuentes)
