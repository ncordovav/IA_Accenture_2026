import json
import os
import urllib.error
import urllib.request

from pydantic import ValidationError
from fastapi import FastAPI
from fastapi.responses import HTMLResponse, JSONResponse
from servicio.esquemas import Consulta

API_URL = os.environ.get("API_URL", "http://api:8000")
app = FastAPI(title="Interfaz de asistente de consultas sobre servicios públicos")

PAGINA = """<!doctype html>
<meta charset="utf-8">
<title>Asistente de consultas sobre servicios públicos</title>
<h1>Asistente de consultas sobre servicios públicos</h1>
<input id="q" size="40" placeholder="Escribe tu pregunta">
<button onclick="preguntar()">Preguntar</button>
<pre id="r"></pre>
<script>
async function preguntar() {
  const q = encodeURIComponent(document.getElementById("q").value);
  const r = await fetch("/preguntar?texto=" + q);
  document.getElementById("r").textContent =
    JSON.stringify(await r.json(), null, 2);
}
</script>"""


def _respuesta_entrada_invalida(exc: ValidationError) -> JSONResponse:
    campos = []
    for err in exc.errors():
        partes = [p for p in err.get("loc", ()) if isinstance(p, str)]
        campos.append(
            {
                "campo": ".".join(partes) or "pregunta",
                "problema": err.get("msg", "Valor no válido."),
            }
        )
    return JSONResponse(
        status_code=422,
        content={
            "codigo": "entrada_invalida",
            "mensaje": "La peticion no cumple el formato esperado.",
            "campos": campos,
        },
    )


@app.get("/", response_class=HTMLResponse)
def inicio():
    return PAGINA


@app.get("/salud")
def salud():
    return {"estado": "ok", "api": API_URL}


@app.get("/preguntar")
def preguntar(texto: str):
    try:
        consulta = Consulta(pregunta=texto)
    except ValidationError as exc:
        return _respuesta_entrada_invalida(exc)

    datos = json.dumps({"pregunta": consulta.pregunta}).encode()
    peticion = urllib.request.Request(
        API_URL + "/consultas",
        data=datos,
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(peticion, timeout=5) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        cuerpo = e.read().decode("utf-8", errors="replace")
        try:
            contenido = json.loads(cuerpo)
        except json.JSONDecodeError:
            contenido = {"detalle": cuerpo}
        return JSONResponse(contenido, status_code=e.code)
    except OSError:
        return JSONResponse(
            {
                "codigo": "api_no_disponible",
                "mensaje": "No se pudo contactar a la API.",
            },
            status_code=502,
        )
