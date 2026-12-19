import json
import os
import urllib.error
import urllib.request

from pydantic import ValidationError
from fastapi import FastAPI
from fastapi.responses import HTMLResponse, JSONResponse, Response
from servicio.esquemas import Consulta

API_URL = os.environ.get("API_URL", "http://api:8000")
app = FastAPI(title="Interfaz de asistente de consultas sobre servicios públicos")

PAGINA_LEGACY = """<!doctype html>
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


PAGINA = """<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Asistente de servicios p&uacute;blicos</title>
  <style>
    :root{--navy:#12335b;--blue:#2563eb;--ink:#172033;--muted:#64748b;--line:#dbe5f0;--shadow:0 18px 45px #0f30561f}
    *{box-sizing:border-box}body{margin:0;color:var(--ink);font-family:Inter,system-ui,sans-serif;background:linear-gradient(145deg,#f8fbff,#eef5ff 52%,#f8fafc);min-height:100vh}
    .wrap{width:min(980px,calc(100% - 32px));margin:auto;padding:34px 0 54px}.hero{display:flex;justify-content:space-between;gap:20px;color:#fff;background:linear-gradient(125deg,#12335b,#1e5aa8);padding:34px;border-radius:24px;box-shadow:var(--shadow)}
    .eyebrow{margin:0 0 10px;color:#bfdbfe;font-size:.78rem;font-weight:800;letter-spacing:.12em;text-transform:uppercase}h1{margin:0;max-width:620px;font-size:clamp(2rem,5vw,3.5rem);line-height:1.04;letter-spacing:-.04em}.sub{max-width:620px;margin:16px 0 0;color:#dbeafe;line-height:1.55}
    .status{display:inline-flex;align-items:center;gap:8px;padding:9px 12px;border:1px solid #ffffff4d;border-radius:999px;color:#e0f2fe;font-size:.82rem;white-space:nowrap}.status:before{content:"";width:8px;height:8px;border-radius:50%;background:#fbbf24}.status.ok:before{background:#4ade80}
    .card{margin-top:24px;padding:26px;background:#fff;border:1px solid var(--line);border-radius:20px;box-shadow:var(--shadow)}h2{margin:0 0 8px;color:var(--navy);font-size:1.25rem}.help{margin:0 0 18px;color:var(--muted);line-height:1.5}
    textarea{width:100%;min-height:112px;padding:15px;resize:vertical;border:1px solid #cbd5e1;border-radius:14px;color:var(--ink);font:inherit;outline:none}textarea:focus{border-color:var(--blue);box-shadow:0 0 0 4px #2563eb1f}
    .actions{display:flex;align-items:center;justify-content:space-between;gap:14px;margin-top:14px}.counter{color:var(--muted);font-size:.85rem}button,.button{display:inline-flex;align-items:center;justify-content:center;border:0;border-radius:11px;padding:11px 18px;color:#fff;background:var(--blue);font:700 .95rem inherit;text-decoration:none;cursor:pointer;transition:.15s}button:hover,.button:hover{background:#1d4ed8;transform:translateY(-1px)}button:disabled{opacity:.6;cursor:wait}
    .layout{display:block}.layout.data-loaded{display:grid;grid-template-columns:minmax(0,1fr) 360px;gap:24px;align-items:start}.layout.no-map.data-loaded{align-items:stretch}.layout.no-map.data-loaded .left-column{display:flex;min-height:100%}.layout.no-map.data-loaded #result-card,.layout.no-map.data-loaded #raw-card{height:100%}.layout.no-map.data-loaded #raw-card{position:static;margin-top:24px;height:calc(100% - 24px)}.layout.no-map.data-loaded .raw-box{height:100%}.layout.no-map.data-loaded .raw{max-height:none}.left-column{min-width:0}.result{display:block}.response-header,.raw-header{display:flex;align-items:center;justify-content:space-between;gap:12px}.copy-button{width:40px;height:40px;padding:0;background:#475569}.copy-button svg{width:19px;height:19px;display:block}.copy-button:hover{background:#334155}.answer{padding:18px;border-left:4px solid var(--blue);border-radius:12px;background:#eff6ff;white-space:pre-wrap;line-height:1.65}.sources{margin-top:18px}.sources h3,.raw-title{margin:0 0 10px;font-size:.95rem;color:var(--navy)}.sources ul{margin:0;padding-left:18px;color:var(--muted);font-size:.84rem;line-height:1.5}.sources a{color:var(--blue);overflow-wrap:anywhere}.raw-card{position:sticky;top:20px;margin-top:24px}.raw-box{padding:14px;border:1px solid #cbd5e1;border-radius:12px;background:#0f172a}.raw-title{color:#bfdbfe}.raw-header .raw-title{color:#bfdbfe}.raw{max-height:620px;margin:0;overflow:auto;color:#dbeafe;font:12px/1.55 ui-monospace,SFMono-Regular,Consolas,monospace;white-space:pre-wrap;word-break:break-word}
    .map-card{background:#f0fdf4;border-color:#bbf7d0}.map-card h2{color:#166534}.map-card p{margin:5px 0;color:#4b5563}.map-notice{background:#eff6ff;border-color:#bfdbfe}.map-notice h2{color:#1d4ed8}.map-notice p{margin:5px 0;color:#475569;line-height:1.5}.map-frame{width:100%;height:520px;margin:18px 0;border:1px solid #bbf7d0;border-radius:14px;background:#fff}.map-actions{display:flex;justify-content:flex-end}.green{background:#15803d}.green:hover{background:#166534}.hidden{display:none}.error{color:#b91c1c;background:#fef2f2;border-color:#fecaca}
    @media(max-width:820px){.wrap{width:calc(100% - 20px);padding-top:10px}.hero{display:block;padding:26px 22px;border-radius:18px}.status{margin-top:20px}.card{padding:20px}.layout,.layout.data-loaded{display:block}.raw-card{position:static;margin-top:24px}.map-card{display:block}.map-card .button,button{margin-top:16px;width:100%}.actions{align-items:stretch;flex-direction:column}}
  </style>
</head>
<body>
<main class="wrap">
  <header class="hero"><div><p class="eyebrow">Asistente RAG &middot; Regi&oacute;n Metropolitana</p><h1>Encuentra servicios p&uacute;blicos cerca de ti.</h1><p class="sub">Consulta direcciones y horarios de atención del Registro Civil, ChileAtiende/IPS (sucursales de pago) y Fonasa con informaci&oacute;n respaldada por fuentes oficiales.</p><p class="sub">Disponible para las comunas de Ñuñoa, Providencia, Las Condes, La Reina, Peñalolén y Macul.</p></div><span id="status" class="status">Comprobando API</span></header>
  <section class="card"><h2>Haz tu consulta</h2><p class="help">Indica el servicio y la comuna que necesitas. Ejemplo: &ldquo;&iquest;Cu&aacute;l es la direcci&oacute;n del Registro Civil de Ñuñoa?&rdquo;</p><form id="form"><textarea id="q" maxlength="500" required placeholder="Escribe tu pregunta..."></textarea><div class="actions"><span id="counter" class="counter">0 / 500 caracteres</span><button id="ask" type="submit">Consultar</button></div></form></section>
  <section id="map-notice" class="card map-notice hidden" role="status"><h2>Mapa no disponible en modo local</h2><p>Para habilitar la opci&oacute;n de mapa interactivo, debes trabajar con una API Key v&aacute;lida configurada.</p></section>
  <div class="layout no-map">
    <div class="left-column">
      <section id="result-card" class="card hidden"><div class="result"><div class="response-header"><h2>Respuesta</h2><button id="copy-answer" class="copy-button" type="button" title="Copiar respuesta" aria-label="Copiar respuesta"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><rect x="8" y="8" width="11" height="11" rx="2"></rect><path d="M16 8V6a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v8a2 2 0 0 0 2 2h2"></path></svg></button></div><div id="answer" class="answer"></div><div id="sources" class="sources"></div></div></section>
      <section id="map-card" class="card map-card hidden"><h2>Mapa interactivo</h2><p>Explora las oficinas y estaciones de Metro cercanas directamente en el mapa georreferenciado.</p><iframe id="map-frame" class="map-frame" title="Mapa interactivo de servicios p&uacute;blicos" loading="lazy"></iframe><div class="map-actions"><a class="button green" href="/descargar-mapa">Descargar mapa HTML</a></div></section>
    </div>
    <aside id="raw-card" class="card raw-card hidden"><div class="raw-box"><div class="raw-header"><h2 class="raw-title">Datos de la API</h2><button id="copy-raw" class="copy-button" type="button" title="Copiar datos JSON" aria-label="Copiar datos JSON"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><rect x="8" y="8" width="11" height="11" rx="2"></rect><path d="M16 8V6a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v8a2 2 0 0 0 2 2h2"></path></svg></button></div><pre id="raw" class="raw">A&uacute;n no hay datos.</pre></div></aside>
  </div>
</main>
<script>
const form=document.getElementById("form"),q=document.getElementById("q"),ask=document.getElementById("ask"),counter=document.getElementById("counter"),layout=document.querySelector(".layout"),resultCard=document.getElementById("result-card"),rawCard=document.getElementById("raw-card"),answer=document.getElementById("answer"),sources=document.getElementById("sources"),raw=document.getElementById("raw"),copyAnswer=document.getElementById("copy-answer"),copyRaw=document.getElementById("copy-raw"),status=document.getElementById("status"),mapCard=document.getElementById("map-card"),mapNotice=document.getElementById("map-notice");
function actualizarContador(){counter.textContent=q.value.trim().length+" / 500 caracteres"}
q.addEventListener("input",actualizarContador);
actualizarContador();
const iconoCopiar='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><rect x="8" y="8" width="11" height="11" rx="2"></rect><path d="M16 8V6a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v8a2 2 0 0 0 2 2h2"></path></svg>',iconoCopiado='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="m5 12 4 4L19 6"></path></svg>';
copyAnswer.addEventListener("click",async()=>{const texto=answer.textContent.trim();if(!texto)return;try{await navigator.clipboard.writeText(texto)}catch(_){const auxiliar=document.createElement("textarea");auxiliar.value=texto;document.body.appendChild(auxiliar);auxiliar.select();document.execCommand("copy");auxiliar.remove()}copyAnswer.innerHTML=iconoCopiado;copyAnswer.title="Respuesta copiada";copyAnswer.setAttribute("aria-label","Respuesta copiada");setTimeout(()=>{copyAnswer.innerHTML=iconoCopiar;copyAnswer.title="Copiar respuesta";copyAnswer.setAttribute("aria-label","Copiar respuesta")},1600)});
copyRaw.addEventListener("click",async()=>{const texto=raw.textContent.trim();if(!texto)return;try{await navigator.clipboard.writeText(texto)}catch(_){const auxiliar=document.createElement("textarea");auxiliar.value=texto;document.body.appendChild(auxiliar);auxiliar.select();document.execCommand("copy");auxiliar.remove()}copyRaw.innerHTML=iconoCopiado;copyRaw.title="Datos copiados";copyRaw.setAttribute("aria-label","Datos copiados");setTimeout(()=>{copyRaw.innerHTML=iconoCopiar;copyRaw.title="Copiar datos JSON";copyRaw.setAttribute("aria-label","Copiar datos JSON")},1600)});
function showSources(list){sources.replaceChildren();if(!list||!list.length)return;const h=document.createElement("h3");h.textContent="Fuentes consultadas";const ul=document.createElement("ul");list.forEach(url=>{const li=document.createElement("li"),a=document.createElement("a");a.href=url;a.target="_blank";a.rel="noopener";a.textContent=url;li.appendChild(a);ul.appendChild(li)});sources.append(h,ul)}
function configurarMapa(mostrar,apiKeyConfigurada,apiDisponible){layout.classList.toggle("no-map",!mostrar);mapNotice.classList.toggle("hidden",!(apiDisponible&&!apiKeyConfigurada));if(mostrar){document.getElementById("map-frame").src="/visualizar-mapa";mapCard.classList.remove("hidden")}else{document.getElementById("map-frame").removeAttribute("src");mapCard.classList.add("hidden")}}
async function checkStatus(){try{const r=await fetch("/estado"),d=await r.json();if(d.api_disponible){status.textContent=d.api_key_configurada?"API conectada":"API local";status.classList.add("ok")}else status.textContent="API no disponible";configurarMapa(Boolean(d.api_key_configurada&&d.mapa_disponible),Boolean(d.api_key_configurada),Boolean(d.api_disponible))}catch(_){status.textContent="API no disponible";configurarMapa(false,false,false)}}
form.addEventListener("submit",async e=>{e.preventDefault();ask.disabled=true;ask.textContent="Consultando...";resultCard.classList.remove("hidden");answer.classList.remove("error");answer.textContent="Buscando informaci\u00f3n...";sources.replaceChildren();try{const r=await fetch("/preguntar?texto="+encodeURIComponent(q.value)),d=await r.json();layout.classList.add("data-loaded");rawCard.classList.remove("hidden");raw.textContent=JSON.stringify(d,null,2);if(!r.ok){answer.classList.add("error");answer.textContent=d.mensaje||d.detail||"No fue posible procesar la consulta.";return}answer.textContent=d.respuesta||"No se obtuvo una respuesta.";showSources(d.fuentes)}catch(_){layout.classList.add("data-loaded");rawCard.classList.remove("hidden");const error={codigo:"interfaz_no_disponible",mensaje:"No se pudo contactar a la interfaz."};raw.textContent=JSON.stringify(error,null,2);answer.classList.add("error");answer.textContent=error.mensaje}finally{ask.disabled=false;ask.textContent="Consultar"}});
checkStatus();
</script>
</body>
</html>"""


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
            "mensaje": "La petición no cumple el formato esperado.",
            "campos": campos,
        },
    )


@app.get("/", response_class=HTMLResponse)
def inicio():
    return PAGINA


@app.get("/salud")
def salud():
    return {"estado": "ok", "api": API_URL}


@app.get("/estado")
def estado():
    try:
        with urllib.request.urlopen(API_URL + "/salud", timeout=5) as respuesta:
            datos = json.loads(respuesta.read())
        modelo = datos.get("modelo_configurado", datos.get("modelo", "sin clave"))
        api_key_configurada = modelo == "real" or datos.get("modelo") == "configurado"
        return {
            "api_disponible": True,
            "modelo": modelo,
            "api_key_configurada": api_key_configurada,
            "mapa_disponible": bool(
                api_key_configurada and datos.get("mapa_disponible")
            ),
        }
    except (urllib.error.HTTPError, urllib.error.URLError, OSError):
        return JSONResponse(
            {
                "api_disponible": False,
                "modelo": "sin conexión",
                "api_key_configurada": False,
                "mapa_disponible": False,
            },
            status_code=200,
        )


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
        with urllib.request.urlopen(peticion, timeout=20) as r:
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


@app.get("/visualizar-mapa", response_class=HTMLResponse)
def visualizar_mapa():
    try:
        with urllib.request.urlopen(API_URL + "/mapa/vista", timeout=10) as respuesta:
            contenido = respuesta.read().decode("utf-8", errors="replace")
        return HTMLResponse(content=contenido, media_type="text/html")
    except urllib.error.HTTPError as exc:
        cuerpo = exc.read().decode("utf-8", errors="replace")
        return HTMLResponse(content=cuerpo, status_code=exc.code)
    except (urllib.error.URLError, OSError):
        return HTMLResponse(
            content="<h1>No se pudo contactar a la API.</h1>",
            status_code=502,
        )


@app.get("/descargar-mapa")
def descargar_mapa():
    try:
        with urllib.request.urlopen(API_URL + "/mapa", timeout=10) as respuesta:
            contenido = respuesta.read()
        return Response(
            content=contenido,
            media_type="text/html",
            headers={
                "Content-Disposition": (
                    'attachment; filename="mapa_servicios_interactivo.html"'
                )
            },
        )
    except urllib.error.HTTPError as exc:
        cuerpo = exc.read().decode("utf-8", errors="replace")
        try:
            contenido = json.loads(cuerpo)
        except json.JSONDecodeError:
            contenido = {"detalle": cuerpo}
        return JSONResponse(contenido, status_code=exc.code)
    except (urllib.error.URLError, OSError):
        return JSONResponse(
            {
                "codigo": "api_no_disponible",
                "mensaje": "No se pudo contactar a la API.",
            },
            status_code=502,
        )
