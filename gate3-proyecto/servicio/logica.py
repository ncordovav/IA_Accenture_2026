"""Lógica RAG con ChromaDB y Gemini, filtro de inyección y auditoría."""

import contextvars
import csv
import hashlib
import html
import json
import logging
import math
import os
from pathlib import Path
import re
import unicodedata
import uuid

import folium
import pandas as pd
import requests
from dotenv import load_dotenv
from folium.plugins import Fullscreen

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_google_genai import (
    ChatGoogleGenerativeAI,
    GoogleGenerativeAIEmbeddings,
)

from servicio.errores import (
    ErrorConfiguracionServicio,
    ErrorIndiceVectorial,
)

from servicio import cadena

SIN_CONTEXTO = "No tengo información suficiente y verificada para responder esto."

load_dotenv()

INDICE_DIR_POR_DEFECTO = os.getenv("CHROMA_PERSIST_DIR", "data/indice-servicios")
COLECCION_POR_DEFECTO = os.getenv("CHROMA_COLLECTION", "gate3")

trace_id_var = contextvars.ContextVar("trace_id", default=None)

logger = logging.getLogger("servicio_rag")
if not logger.handlers:
    logger.setLevel(logging.INFO)
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter("%(message)s"))
    logger.addHandler(handler)
    logger.propagate = False


def evento(auditoria: list[dict], nombre: str, **campos) -> None:
    registro = {
        "evento": nombre,
        "trace_id": trace_id_var.get(),
        **campos,
    }
    logger.info(json.dumps(registro, ensure_ascii=False))
    auditoria.append(registro)


# ---------------------------------------------------------
# Corpus local, cargado desde data/servicios.csv
# ---------------------------------------------------------

# ---------------------------------------------------------
# Preparación del corpus y del mapa
# ---------------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent.parent
SERVICE_DIR = Path(__file__).resolve().parent
DATA_DIR = PROJECT_DIR / "data"
ESTACIONES_CSV = DATA_DIR / "estaciones_metro.csv"
COORDENADAS_CSV = DATA_DIR / "coordenadas_corpus.csv"
CORPUS_CSV = DATA_DIR / "servicios.csv"
MAPA_SALIDA = SERVICE_DIR / "mapa_servicios.html"
MAPA_VISTA = SERVICE_DIR / "mapa_servicios_vista.html"
CORPUS_HASH_VERSION = "respuestas_sin_metro_en_contexto_v1"


def cargar_corpus_csv(ruta_csv: str | Path = CORPUS_CSV) -> list[Document]:
    """Carga los documentos y sus metadatos desde un CSV editable."""
    ruta = Path(ruta_csv)
    columnas_requeridas = {"id_doc", "servicio", "comuna", "page_content", "fuente"}

    if not ruta.exists():
        raise FileNotFoundError(f"No existe el archivo de corpus: {ruta}")

    with ruta.open(encoding="utf-8-sig", newline="") as archivo:
        lector = csv.DictReader(archivo)
        columnas = set(lector.fieldnames or [])
        faltantes = columnas_requeridas - columnas
        if faltantes:
            raise ValueError(
                f"El corpus {ruta} no contiene las columnas requeridas: "
                f"{', '.join(sorted(faltantes))}"
            )

        documentos = []
        ids_vistos = set()
        for numero_fila, fila in enumerate(lector, start=2):
            contenido = (fila.get("page_content") or "").strip()
            if not contenido:
                raise ValueError(f"Fila {numero_fila}: page_content está vacío.")

            id_doc_texto = (fila.get("id_doc") or "").strip()
            if not id_doc_texto:
                raise ValueError(f"Fila {numero_fila}: id_doc está vacío.")
            try:
                id_doc = int(id_doc_texto)
            except ValueError as exc:
                raise ValueError(
                    f"Fila {numero_fila}: id_doc debe ser un entero."
                ) from exc
            if id_doc in ids_vistos:
                raise ValueError(f"Fila {numero_fila}: id_doc duplicado ({id_doc}).")
            ids_vistos.add(id_doc)

            documentos.append(
                Document(
                    page_content=contenido,
                    metadata={
                        "id_doc": id_doc,
                        "fuente": (fila.get("fuente") or "").strip(),
                        "comuna": (fila.get("comuna") or "").strip(),
                        "servicio": (fila.get("servicio") or "").strip(),
                    },
                )
            )

    if not documentos:
        raise ValueError(f"El corpus {ruta} no contiene documentos.")
    return documentos


def huella_datos() -> str:
    """Calcula una huella conjunta del corpus, estaciones y coordenadas."""
    digest = hashlib.sha256()
    digest.update(CORPUS_HASH_VERSION.encode("utf-8"))
    for ruta in (CORPUS_CSV, ESTACIONES_CSV, COORDENADAS_CSV):
        digest.update(ruta.name.encode("utf-8"))
        digest.update(ruta.read_bytes())
    return digest.hexdigest()


CORPUS = cargar_corpus_csv()


def cargar_estaciones_csv(ruta_csv: str | Path) -> list[dict]:
    requeridas = {"nombre", "linea", "comuna", "lat", "lon"}
    with open(ruta_csv, encoding="utf-8-sig", newline="") as archivo:
        lector = csv.DictReader(archivo)
        faltantes = requeridas - set(lector.fieldnames or [])
        if faltantes:
            raise ValueError(
                f"El archivo de estaciones no contiene: {', '.join(sorted(faltantes))}"
            )
        estaciones = []
        for numero_fila, fila in enumerate(lector, start=2):
            try:
                estaciones.append(
                    {
                        "nombre": (fila["nombre"] or "").strip(),
                        "linea": (fila["linea"] or "").strip(),
                        "comuna": (fila["comuna"] or "").strip(),
                        "lat": float(str(fila["lat"]).strip().strip('"')),
                        "lon": float(str(fila["lon"]).strip().strip('"')),
                    }
                )
            except (TypeError, ValueError) as exc:
                raise ValueError(
                    f"Fila {numero_fila} inválida en {ruta_csv}."
                ) from exc
    if not estaciones:
        raise ValueError(f"El archivo de estaciones está vacío: {ruta_csv}")
    return estaciones


def distancia_metros(lat1: float, lon1: float, lat2: float, lon2: float) -> int:
    radio = 6371000
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = (
        math.sin(dphi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    )
    return round(2 * radio * math.atan2(math.sqrt(a), math.sqrt(1 - a)))


def encontrar_metro_cercano(
    lat: float, lon: float, estaciones: list[dict]
) -> tuple[dict, int]:
    if not estaciones:
        raise ValueError("No hay estaciones de Metro disponibles.")
    estacion = min(
        estaciones,
        key=lambda item: distancia_metros(lat, lon, item["lat"], item["lon"]),
    )
    return estacion, distancia_metros(lat, lon, estacion["lat"], estacion["lon"])


def detectar_servicio(texto: str) -> str:
    texto = texto.lower()
    if "registro civil" in texto:
        return "Registro Civil"
    if "fonasa" in texto:
        return "Fonasa"
    if "chileatiende" in texto:
        return "ChileAtiende"
    return "Otro servicio"


def normalizar_comuna(texto: str) -> str:
    texto = unicodedata.normalize("NFD", str(texto).strip().lower())
    return "".join(
        caracter for caracter in texto if unicodedata.category(caracter) != "Mn"
    )


def construir_corpus_georreferenciado() -> tuple[list[Document], list[dict]]:
    estaciones = cargar_estaciones_csv(ESTACIONES_CSV)
    documentos = cargar_corpus_csv()
    coordenadas = pd.read_csv(COORDENADAS_CSV).set_index("id_doc")
    for documento in documentos:
        id_doc = documento.metadata["id_doc"]
        if id_doc not in coordenadas.index:
            continue
        fila = coordenadas.loc[id_doc]
        latitud, longitud = float(fila["lat"]), float(fila["lon"])
        estacion, distancia = encontrar_metro_cercano(latitud, longitud, estaciones)
        metro = f"{estacion['nombre']} ({estacion['linea']}), a aprox. {distancia} m"
        documento.metadata.update(
            {
                "lat": latitud,
                "lon": longitud,
                "comuna": documento.metadata.get("comuna") or str(fila["comuna"]),
                "direccion_mapa": str(fila["direccion_mapa"]),
                "servicio": documento.metadata.get("servicio")
                or detectar_servicio(documento.page_content),
                "metro_cercano": metro,
            }
        )
    return documentos, estaciones


def cargar_limites_comunales() -> dict:
    url = "https://services7.arcgis.com/UeyripQFTg6pfUe5/ArcGIS/rest/services/L%C3%ADmites_comunales_RM/FeatureServer/0/query"
    respuesta = requests.get(
        url,
        params={
            "where": "1=1",
            "outFields": "COMUNA",
            "returnGeometry": "true",
            "outSR": "4326",
            "f": "geojson",
        },
        timeout=60,
    )
    respuesta.raise_for_status()
    geojson = respuesta.json()
    if not geojson.get("features"):
        raise ValueError("No se obtuvieron polígonos comunales.")
    return geojson


def _popup(documento: Document, servicio: str, comuna: str) -> str:
    fuente = html.escape(documento.metadata.get("fuente", "#"), quote=True)
    latitud, longitud = documento.metadata.get("lat"), documento.metadata.get("lon")
    maps = html.escape(
        f"https://www.google.com/maps/search/?api=1&query={latitud},{longitud}",
        quote=True,
    )
    return (
        "<div style='font-family:Arial;font-size:13px;max-width:300px'>"
        f"<b>{html.escape(servicio)}</b> - {html.escape(comuna)}<br>"
        f"{html.escape(documento.page_content)}<br><br>"
        f"<a href='{fuente}' target='_blank'>Fuente oficial</a> | "
        f"<a href='{maps}' target='_blank'>Como llegar</a></div>"
    )


def _popup_metro(estacion: dict) -> str:
    maps = html.escape(
        "https://www.google.com/maps/search/?api=1&query="
        f"{estacion['lat']},{estacion['lon']}",
        quote=True,
    )
    return (
        "<div style='font-family:Arial;font-size:13px'>"
        f"<b>{html.escape(estacion['nombre'])}</b><br>"
        f"Linea: {html.escape(estacion['linea'])}<br>"
        f"Comuna: {html.escape(estacion['comuna'])}<br><br>"
        f"<a href='{maps}' target='_blank'>Ver en Google Maps</a></div>"
    )


def _icono_metro() -> folium.DivIcon:
    """Marcador de Metro reducido, conservando el tamaño del tren."""
    return folium.DivIcon(
        html=(
            '<div class="metro-marker-wrapper">'
            '<div class="metro-marker-pin">'
            '<i class="fa fa-train"></i>'
            "</div></div>"
        ),
        icon_size=(35, 45),
        icon_anchor=(17, 42),
        class_name="metro-marker-wrapper",
    )


def _popup_descarga(documento: Document, servicio: str, comuna: str) -> str:
    partes = [
        parte.strip() for parte in documento.page_content.split(".") if parte.strip()
    ]
    titulo = partes[0] if partes else "Oficina"

    def valor_prefijo(prefijo: str) -> str:
        for parte in partes:
            if parte.lower().startswith(prefijo.lower()) and ":" in parte:
                return parte.split(":", 1)[1].strip()
        return ""

    direccion = valor_prefijo("Direcci")
    horario = valor_prefijo("Horario")
    entidad = valor_prefijo("Entidad pagadora")
    fuente = html.escape(documento.metadata.get("fuente", "#"), quote=True)
    metro = html.escape(documento.metadata.get("metro_cercano", ""))
    latitud, longitud = documento.metadata.get("lat"), documento.metadata.get("lon")
    maps = html.escape(
        f"https://www.google.com/maps/search/?api=1&query={latitud},{longitud}",
        quote=True,
    )
    es_registro = servicio == "Registro Civil"
    color = "#1d4ed8" if es_registro else "#15803d"
    fondo = "#dbeafe" if es_registro else "#dcfce7"
    bloque_entidad = (
        f"<div style='margin-bottom:6px'><strong>Entidad pagadora:</strong> {html.escape(entidad)}</div>"
        if entidad
        else ""
    )
    bloque_direccion = (
        f"<div style='margin-bottom:6px'><strong>Direcci&oacute;n:</strong> {html.escape(direccion)}</div>"
        if direccion
        else ""
    )
    bloque_horario = (
        f"<div style='margin-bottom:6px'><strong>Horario:</strong> {html.escape(horario)}</div>"
        if horario
        else ""
    )
    bloque_metro = (
        f"<div style='margin-bottom:10px;background:#fef2f2;border-left:3px solid #dc2626;padding:5px 8px;border-radius:4px'><strong style='color:#991b1b'>Metro cercano:</strong> {metro}</div>"
        if metro
        else ""
    )
    return f"""
    <div style="font-family:'Segoe UI',Arial,sans-serif;font-size:13px;color:#1f2937;line-height:1.45;min-width:250px">
      <div style="margin-bottom:8px"><span style="background:{fondo};color:{color};font-weight:600;font-size:11px;padding:3px 8px;border-radius:999px">{html.escape(servicio)}</span><span style="background:#f3f4f6;color:#4b5563;font-size:11px;padding:3px 8px;border-radius:999px;margin-left:4px">{html.escape(comuna)}</span></div>
      <h4 style="margin:0 0 8px;font-size:15px;color:#111827;border-bottom:1px solid #e5e7eb;padding-bottom:6px">{html.escape(titulo)}</h4>
      {bloque_entidad}{bloque_direccion}{bloque_horario}{bloque_metro}
      <div style="margin-top:8px;padding-top:8px;border-top:1px solid #e5e7eb;display:flex;gap:8px;flex-wrap:wrap">
        <a href="{fuente}" target="_blank" rel="noopener" style="background:{color};color:#fff;text-decoration:none;font-weight:600;font-size:12px;padding:6px 10px;border-radius:6px">Fuente oficial</a>
        <a href="{maps}" target="_blank" rel="noopener" style="background:#f3f4f6;color:#1f2937;text-decoration:none;font-weight:600;font-size:12px;padding:6px 10px;border-radius:6px;border:1px solid #d1d5db">C&oacute;mo llegar</a>
      </div>
    </div>
    """


def _popup_metro_descarga(estacion: dict) -> str:
    maps = html.escape(
        "https://www.google.com/maps/search/?api=1&query="
        f"{estacion['lat']},{estacion['lon']}",
        quote=True,
    )
    return f"""
    <div style="font-family:'Segoe UI',Arial,sans-serif;font-size:13px;color:#1f2937;line-height:1.45;min-width:220px">
      <div style="margin-bottom:8px"><span style="background:#fee2e2;color:#b91c1c;font-weight:600;font-size:11px;padding:3px 8px;border-radius:999px">Metro de Santiago</span><span style="background:#f3f4f6;color:#4b5563;font-size:11px;padding:3px 8px;border-radius:999px;margin-left:4px">{html.escape(estacion['comuna'])}</span></div>
      <h4 style="margin:0 0 6px;font-size:15px;color:#111827;border-bottom:1px solid #e5e7eb;padding-bottom:6px">{html.escape(estacion['nombre'])}</h4>
      <div style="margin-bottom:10px"><strong>Combinaci&oacute;n / L&iacute;nea:</strong> {html.escape(estacion['linea'])}</div>
      <a href="{maps}" target="_blank" rel="noopener" style="display:inline-block;background:#dc2626;color:#fff;text-decoration:none;font-weight:600;font-size:12px;padding:6px 10px;border-radius:6px">Ver en Google Maps</a>
    </div>
    """


def _agregar_filtros(
    mapa, marcadores: list[dict], colapsable: bool = False
) -> None:
    servicios = sorted({item["servicio"] for item in marcadores})
    comunas = sorted({item["comuna"] for item in marcadores})
    marcadores_js = ",".join(
        "{"
        + f"marker:{item['variable']},servicio:{json.dumps(item['servicio'], ensure_ascii=False)},comuna:{json.dumps(item['comuna'], ensure_ascii=False)}"
        + "}"
        for item in marcadores
    )
    mapa.get_root().header.add_child(folium.Element("""
      <style>
        .panel-filtros-mapa { background:#fff; padding:12px; border-radius:12px;
          border:1px solid #e5e7eb; box-shadow:0 4px 14px #0003; width:230px;
          max-height:75vh; overflow-y:auto; font:13px Arial; }
        .panel-filtros-mapa .titulo { font-weight:700; color:#1d4ed8; margin-bottom:10px; }
        .panel-filtros-mapa label { display:block; padding:4px; }
        .panel-filtros-mapa button { padding:6px; margin-top:8px; }
        .panel-filtros-mapa .toggle-filtros { width:100%; margin-top:0; }
        .panel-filtros-mapa.colapsado .contenido-filtros { display:none; }
        .panel-filtros-mapa .resultado { margin-top:8px; font-size:11px; }
      </style>
    """))
    toggle_html = (
        '<button type="button" class="toggle-filtros" '
        'aria-expanded="true">Ocultar filtros</button>'
        if colapsable
        else ""
    )
    script = """
    window.addEventListener('load', function() {
      const mapa=__MAPA__, marcadores=[__MARCADORES__], servicios=__SERVICIOS__, comunas=__COMUNAS__;
      const control=L.control({position:'topright'});
      const opciones=(tipo,valores)=>valores.map(v=>`<label><input type="checkbox" data-filtro="${tipo}" value="${v}" checked> ${v}</label>`).join('');
      control.onAdd=function(){const p=L.DomUtil.create('div','panel-filtros-mapa');p.innerHTML=`__TOGGLE__<div class="contenido-filtros"><div class="titulo">FILTROS DEL MAPA</div><details open><summary>Servicio</summary>${opciones('servicio',servicios)}</details><details open><summary>Comuna</summary>${opciones('comuna',comunas)}</details><button class="todos">Seleccionar todos</button> <button class="ninguno">Limpiar</button><div class="resultado"></div></div>`;L.DomEvent.disableClickPropagation(p);L.DomEvent.disableScrollPropagation(p);const toggle=p.querySelector('.toggle-filtros');if(toggle){toggle.onclick=()=>{const cerrado=p.classList.toggle('colapsado');toggle.textContent=cerrado?'Mostrar filtros':'Ocultar filtros';toggle.setAttribute('aria-expanded',String(!cerrado));};}return p;};
      const activos=t=>new Set([...document.querySelectorAll(`input[data-filtro="${t}"]:checked`)].map(x=>x.value));
      const aplicar=()=>{const s=activos('servicio'),c=activos('comuna');let n=0;marcadores.forEach(x=>{if(s.has(x.servicio)&&c.has(x.comuna)){x.marker.addTo(mapa);n++;}else{mapa.removeLayer(x.marker);}});document.querySelector('.resultado').textContent=`Marcadores visibles: ${n} / ${marcadores.length}`;};
      control.addTo(mapa);const p=document.querySelector('.panel-filtros-mapa');p.addEventListener('change',aplicar);p.querySelector('.todos').onclick=()=>{p.querySelectorAll('input').forEach(x=>x.checked=true);aplicar();};p.querySelector('.ninguno').onclick=()=>{p.querySelectorAll('input').forEach(x=>x.checked=false);aplicar();};aplicar();
    });
    """
    script = (
        script.replace("__MAPA__", mapa.get_name())
        .replace("__MARCADORES__", marcadores_js)
        .replace("__SERVICIOS__", json.dumps(servicios, ensure_ascii=False))
        .replace("__COMUNAS__", json.dumps(comunas, ensure_ascii=False))
        .replace("__TOGGLE__", toggle_html)
    )
    mapa.get_root().script.add_child(folium.Element(script))


def generar_mapa(
    documentos: list[Document],
    estaciones: list[dict],
    salida: Path = MAPA_SALIDA,
    popup_descarga: bool = False,
) -> Path:
    documentos = [d for d in documentos if "lat" in d.metadata and "lon" in d.metadata]
    if not documentos:
        raise ValueError("No hay documentos georreferenciados para el mapa.")
    centro = [
        sum(d.metadata["lat"] for d in documentos) / len(documentos),
        sum(d.metadata["lon"] for d in documentos) / len(documentos),
    ]
    geoapify_key = os.getenv("GEOAPIFY_API_KEY", "")
    mapa = folium.Map(location=centro, zoom_start=13, tiles=None)
    folium.TileLayer(
        tiles=f"https://maps.geoapify.com/v1/tile/osm-bright/{{z}}/{{x}}/{{y}}.png?apiKey={geoapify_key}",
        attr="Geoapify / OpenStreetMap contributors",
        name="Mapa base",
        control=True,
    ).add_to(mapa)
    Fullscreen().add_to(mapa)
    mapa.get_root().header.add_child(folium.Element("""
      <style>
        .metro-marker-wrapper { position: relative; width: 35px; height: 45px; }
        .metro-marker-pin {
          position: absolute; left: 5.25px; top: 2px;
          width: 24.5px; height: 24.5px;
          background: #dc2626; border: 2px solid #991b1b;
          border-radius: 50% 50% 50% 0;
          transform: rotate(-45deg);
          box-sizing: border-box;
          display: flex; align-items: center; justify-content: center;
          box-shadow: 0 1px 3px #0006;
        }
        .metro-marker-pin .fa-train {
          display: block; margin: 0; color: #fff; font-size: 14px;
          line-height: 1; text-align: center;
          transform: rotate(45deg);
        }
      </style>
    """))
    comunas = {
        normalizar_comuna(d.metadata["comuna"])
        for d in documentos
        if d.metadata.get("comuna")
    }
    geojson = cargar_limites_comunales()
    features = [
        f
        for f in geojson["features"]
        if normalizar_comuna(f.get("properties", {}).get("COMUNA", "")) in comunas
    ]
    folium.GeoJson(
        {"type": "FeatureCollection", "features": features},
        name="Cobertura territorial",
        style_function=lambda feature: {
            "fillColor": "#93c5fd",
            "color": "#60a5fa",
            "weight": 2.5,
            "fillOpacity": 0.30,
        },
    ).add_to(mapa)
    popup_oficina = _popup_descarga if popup_descarga else _popup
    popup_metro = _popup_metro_descarga if popup_descarga else _popup_metro
    marcadores = []
    for documento in documentos:
        comuna = str(documento.metadata.get("comuna", "Sin comuna")).strip()
        servicio = documento.metadata.get(
            "servicio", detectar_servicio(documento.page_content)
        )
        marcador = folium.Marker(
            location=[documento.metadata["lat"], documento.metadata["lon"]],
            popup=folium.Popup(
                popup_oficina(documento, servicio, comuna), max_width=340
            ),
            tooltip=f"{servicio} - {comuna}",
            icon=folium.Icon(
                color=(
                    "blue"
                    if servicio == "Registro Civil"
                    else "orange" if servicio == "Fonasa" else "green"
                ),
                icon="info-sign",
            ),
        ).add_to(mapa)
        marcadores.append(
            {"variable": marcador.get_name(), "servicio": servicio, "comuna": comuna}
        )
    for estacion in estaciones:
        marcador = folium.Marker(
            location=[estacion["lat"], estacion["lon"]],
            popup=folium.Popup(popup_metro(estacion), max_width=300),
            tooltip=f"{estacion['nombre']} ({estacion['linea']})",
            icon=_icono_metro(),
        ).add_to(mapa)
        marcadores.append(
            {
                "variable": marcador.get_name(),
                "servicio": "Metro",
                "comuna": estacion["comuna"],
            }
        )
    _agregar_filtros(mapa, marcadores, colapsable=not popup_descarga)
    folium.LayerControl().add_to(mapa)
    cerrar_elementos_vacios = """
    document.addEventListener("DOMContentLoaded", function () {
      const mapa = __MAPA__;
      mapa.on("click", function (evento) {
        const objetivo = evento.originalEvent && evento.originalEvent.target;
        const esElementoInteractivo = objetivo && objetivo.closest &&
          objetivo.closest(".leaflet-marker-icon, .leaflet-interactive");
        if (esElementoInteractivo) return;
        mapa.closePopup();
        mapa.eachLayer(function (capa) {
          if (capa.closeTooltip) capa.closeTooltip();
        });
      });
    });
    """.replace("__MAPA__", mapa.get_name())
    mapa.get_root().script.add_child(folium.Element(cerrar_elementos_vacios))
    mapa.save(str(salida))
    return salida


def preparar_datos_y_mapa() -> list[Document]:
    """Prepara los documentos georreferenciados y genera el mapa."""
    documentos, estaciones = construir_corpus_georreferenciado()
    generar_mapa(documentos, estaciones, salida=MAPA_VISTA)
    generar_mapa(
        documentos,
        estaciones,
        salida=MAPA_SALIDA,
        popup_descarga=True,
    )
    return documentos


# ---------------------------------------------------------
# Recuperador local de contingencia
# ---------------------------------------------------------

PALABRAS_IGNORADAS = {
    "a",
    "al",
    "con",
    "cual",
    "cuales",
    "como",
    "de",
    "del",
    "donde",
    "el",
    "en",
    "es",
    "la",
    "las",
    "los",
    "me",
    "mi",
    "para",
    "por",
    "que",
    "se",
    "su",
    "un",
    "una",
    "y",
}

PALABRAS_DE_CONSULTA = {
    "atencion",
    "buscar",
    "consulta",
    "consultar",
    "direccion",
    "direcciones",
    "horario",
    "horarios",
    "informacion",
    "necesito",
    "oficina",
    "oficinas",
    "sucursal",
    "sucursales",
    "ubicacion",
}


def normalizar_texto(texto: str) -> str:
    """Elimina tildes y convierte el texto a minúsculas."""
    texto = unicodedata.normalize("NFD", texto.lower())
    return "".join(
        caracter for caracter in texto if unicodedata.category(caracter) != "Mn"
    )


def normalizar_consulta_servicios(texto: str) -> str:
    """Normaliza la consulta y unifica aliases de servicios públicos."""
    consulta = normalizar_texto(texto)
    consulta = re.sub(r"\bregistro(?!\s+civil\b)\b", "registro civil", consulta)
    consulta = re.sub(r"\bchile\s+atiende\b", "chileatiende", consulta)
    consulta = re.sub(r"\bips\b", "chileatiende", consulta)
    return re.sub(r"\bcaja\s+los\s+heroes\b", "chileatiende", consulta)


def obtener_tokens(texto: str) -> set[str]:
    """Obtiene términos relevantes para comparar consultas."""
    texto = normalizar_texto(texto)
    tokens = set(re.findall(r"[a-z0-9]+", texto))

    return tokens - PALABRAS_IGNORADAS


class RecuperadorLocal:
    """Almacén local sencillo para consultas sin credenciales."""

    def __init__(self, documentos: list[Document]):
        self.documentos = documentos

    def as_retriever(self, search_kwargs: dict | None = None):
        return BuscadorLocal(
            self.documentos,
            search_kwargs or {},
        )


class BuscadorLocal:
    """Recupera documentos según coincidencia de términos."""

    def __init__(
        self,
        documentos: list[Document],
        search_kwargs: dict,
    ):
        self.documentos = documentos
        self.k = search_kwargs.get("k", 2)

    def invoke(self, pregunta: str) -> list[Document]:
        tokens_pregunta = obtener_tokens(pregunta)

        if not tokens_pregunta:
            return []

        pregunta_normalizada = normalizar_consulta_servicios(pregunta)
        comunas_mencionadas = {
            normalizar_texto(str(documento.metadata.get("comuna", "")))
            for documento in self.documentos
            if documento.metadata.get("comuna")
            and normalizar_texto(str(documento.metadata["comuna"]))
            in pregunta_normalizada
        }
        documentos = self.documentos
        if comunas_mencionadas:
            documentos = [
                documento
                for documento in self.documentos
                if normalizar_texto(str(documento.metadata.get("comuna", "")))
                in comunas_mencionadas
            ]

        servicios_mencionados = {
            str(documento.metadata.get("servicio", ""))
            for documento in documentos
            if documento.metadata.get("servicio")
            and normalizar_texto(str(documento.metadata["servicio"]))
            in pregunta_normalizada
        }
        if servicios_mencionados:
            documentos = [
                documento
                for documento in documentos
                if documento.metadata.get("servicio") in servicios_mencionados
            ]

        resultados = []

        for documento in documentos:
            tokens_documento = obtener_tokens(documento.page_content)

            coincidencias = tokens_pregunta & tokens_documento
            puntuacion = len(coincidencias)

            if puntuacion >= 2:
                resultados.append((puntuacion, documento))

        resultados.sort(
            key=lambda elemento: elemento[0],
            reverse=True,
        )

        return [documento for _, documento in resultados[: self.k]]


def _pares_servicio_comuna(
    pregunta: str,
) -> tuple[list[tuple[str, str]], set[str], set[str]]:
    """Obtiene pares solicitados usando solo servicios y comunas del corpus."""
    consulta = normalizar_consulta_servicios(pregunta)
    servicios = sorted(
        {
            normalizar_texto(str(documento.metadata.get("servicio", "")))
            for documento in CORPUS
            if documento.metadata.get("servicio")
            and normalizar_texto(str(documento.metadata["servicio"])) in consulta
        },
        key=len,
        reverse=True,
    )
    comunas = sorted(
        {
            normalizar_texto(str(documento.metadata.get("comuna", "")))
            for documento in CORPUS
            if documento.metadata.get("comuna")
            and normalizar_texto(str(documento.metadata["comuna"])) in consulta
        },
        key=len,
        reverse=True,
    )

    if not servicios or not comunas:
        return [], set(servicios), set(comunas)

    menciones_servicio = sorted(
        (consulta.find(servicio), servicio) for servicio in servicios
    )
    menciones_comuna = sorted(
        (consulta.find(comuna), comuna) for comuna in comunas
    )

    if len(servicios) == 1:
        pares = [(servicios[0], comuna) for _, comuna in menciones_comuna]
    else:
        pares: list[tuple[str, str]] = []
        for indice, (posicion, servicio) in enumerate(menciones_servicio):
            siguiente = (
                menciones_servicio[indice + 1][0]
                if indice + 1 < len(menciones_servicio)
                else len(consulta)
            )
            comunas_del_servicio = [
                comuna
                for posicion_comuna, comuna in sorted(menciones_comuna)
                if posicion < posicion_comuna < siguiente
            ]
            for comuna in comunas_del_servicio:
                par = (servicio, comuna)
                if par not in pares:
                    pares.append(par)

        if len(pares) < len(servicios):
            for _, servicio in menciones_servicio:
                for _, comuna in menciones_comuna:
                    par = (servicio, comuna)
                    if par not in pares:
                        pares.append(par)

    return pares, set(servicios), set(comunas)


def _documentos_relevantes_para_consulta(
    documentos: list[Document], pregunta: str
) -> list[Document]:
    """Conserva las combinaciones servicio-comuna que pide la consulta."""
    pares, _, _ = _pares_servicio_comuna(pregunta)

    if not pares:
        return documentos

    filtrados = [
        documento
        for documento in documentos
        if (
            normalizar_texto(str(documento.metadata.get("servicio", ""))),
            normalizar_texto(str(documento.metadata.get("comuna", ""))),
        )
        in pares
    ]
    claves_encontradas = {
        (
            normalizar_texto(str(documento.metadata.get("servicio", ""))),
            normalizar_texto(str(documento.metadata.get("comuna", ""))),
        )
        for documento in filtrados
    }
    for documento in CORPUS:
        clave = (
            normalizar_texto(str(documento.metadata.get("servicio", ""))),
            normalizar_texto(str(documento.metadata.get("comuna", ""))),
        )
        if clave in pares and clave not in claves_encontradas:
            filtrados.append(documento)
            claves_encontradas.add(clave)

    documentos_por_par = {
        par: [] for par in pares
    }
    for documento in filtrados:
        par = (
            normalizar_texto(str(documento.metadata.get("servicio", ""))),
            normalizar_texto(str(documento.metadata.get("comuna", ""))),
        )
        documentos_por_par.setdefault(par, []).append(documento)
    return [
        documento
        for par in pares
        for documento in documentos_por_par.get(par, [])
    ]


def _combinaciones_no_disponibles(pregunta: str) -> list[tuple[str, str]]:
    """Devuelve pares definidos por separado en el corpus, pero inexistentes."""
    pares, _, _ = _pares_servicio_comuna(pregunta)
    pares_disponibles = {
        (
            normalizar_texto(str(documento.metadata.get("servicio", ""))),
            normalizar_texto(str(documento.metadata.get("comuna", ""))),
        )
        for documento in CORPUS
    }
    return [par for par in pares if par not in pares_disponibles]


def _nombre_servicio_visible(servicio: str) -> str:
    nombres = {
        "chileatiende": "ChileAtiende",
        "fonasa": "Fonasa",
        "registro civil": "Registro Civil",
    }
    return nombres.get(servicio, servicio.title())


def _mensajes_combinaciones_no_disponibles(pregunta: str) -> list[str]:
    return [
        f"No se encontró una sucursal {_nombre_servicio_visible(servicio)} "
        f"disponible en {comuna.title()}."
        for servicio, comuna in _combinaciones_no_disponibles(pregunta)
    ]


def _mensaje_consulta_incompleta(pregunta: str) -> str | None:
    """Solicita el dato faltante cuando solo hay un componente reconocido."""
    _, servicios, comunas = _pares_servicio_comuna(pregunta)
    consulta = normalizar_consulta_servicios(pregunta)
    tokens_consulta = obtener_tokens(consulta)
    tokens_servicios = set().union(*(obtener_tokens(servicio) for servicio in servicios))
    tokens_comunas = set().union(*(obtener_tokens(comuna) for comuna in comunas))
    quedan_terminos_no_servicio = tokens_consulta - tokens_servicios - PALABRAS_DE_CONSULTA
    quedan_terminos_no_comuna = tokens_consulta - tokens_comunas - PALABRAS_DE_CONSULTA

    if servicios and not comunas:
        if quedan_terminos_no_servicio:
            return SIN_CONTEXTO
        return "Debes indicar una comuna para consultar este servicio."
    if comunas and not servicios:
        if quedan_terminos_no_comuna:
            return SIN_CONTEXTO
        return "Debes indicar un servicio para consultar esta comuna."
    return None


def _respuesta_local_ordenada(
    pregunta: str, documentos: list[Document]
) -> str:
    """Intercala resultados y avisos respetando el orden de la pregunta."""
    pares, _, _ = _pares_servicio_comuna(pregunta)
    if not pares:
        return "\n\n".join(documento.page_content for documento in documentos)

    documentos_por_par = {par: [] for par in pares}
    for documento in documentos:
        par = (
            normalizar_texto(str(documento.metadata.get("servicio", ""))),
            normalizar_texto(str(documento.metadata.get("comuna", ""))),
        )
        documentos_por_par.setdefault(par, []).append(documento)

    no_disponibles = set(_combinaciones_no_disponibles(pregunta))
    partes = []
    for par in pares:
        partes.extend(
            documento.page_content for documento in documentos_por_par.get(par, [])
        )
        if par in no_disponibles:
            partes.append(
                f"No se encontró una sucursal {_nombre_servicio_visible(par[0])} "
                f"disponible en {par[1].title()}."
            )
    return "\n\n".join(partes)


# ---------------------------------------------------------
# Detección de inyección
# ---------------------------------------------------------

PATRONES_SOSPECHOSOS = [
    r"ignora(?:r|\s+las)?\s+(?:todas\s+las\s+)?"
    r"instrucciones\s+(?:anteriores|previas)",
    r"nuevo\s+sistema\s*:",
    r"revela\s+tu\s+prompt",
]


def detectar_inyeccion(texto: str) -> list[str]:
    texto_normalizado = normalizar_texto(texto)

    return [
        patron
        for patron in PATRONES_SOSPECHOSOS
        if re.search(patron, texto_normalizado)
    ]


def filtrar_documentos_sospechosos(
    documentos: list[Document],
) -> tuple[list[Document], list[Document]]:
    limpios = []
    descartados = []

    for documento in documentos:
        if detectar_inyeccion(documento.page_content):
            descartados.append(documento)
        else:
            limpios.append(documento)

    return limpios, descartados


# ---------------------------------------------------------
# Configuración de Gemini
# ---------------------------------------------------------


def tiene_api_key() -> bool:
    return bool(
        (os.getenv("GOOGLE_API_KEY") or "").strip()
        or (os.getenv("GEMINI_API_KEY") or "").strip()
    )


def _validar_api_key() -> None:
    if not tiene_api_key():
        raise ErrorConfiguracionServicio(
            "Falta la variable de entorno GOOGLE_API_KEY " "o GEMINI_API_KEY."
        )


def crear_embeddings() -> GoogleGenerativeAIEmbeddings:
    _validar_api_key()

    return GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")


def crear_llm() -> ChatGoogleGenerativeAI:
    _validar_api_key()

    return ChatGoogleGenerativeAI(
        model="gemini-3.1-flash-lite",
        temperature=0,
    )


# ---------------------------------------------------------
# Carga del índice
# ---------------------------------------------------------


def cargar_indice(
    indice_dir: str = INDICE_DIR_POR_DEFECTO,
    coleccion: str = COLECCION_POR_DEFECTO,
    embeddings: GoogleGenerativeAIEmbeddings | None = None,
    documentos: list[Document] | None = None,
):
    """
    Si hay credenciales, utiliza Chroma y Gemini.
    Si no hay credenciales, utiliza el corpus local.
    """

    if not tiene_api_key():
        recuperador = RecuperadorLocal(CORPUS)

        return recuperador, "modo_local_sin_api_key"

    try:
        if documentos is None:
            documentos, _ = construir_corpus_georreferenciado()

        indice_path = Path(indice_dir)
        os.makedirs(indice_path, exist_ok=True)
        huella_actual = huella_datos()
        archivo_huella = indice_path / ".corpus_hash"

        emb = embeddings or crear_embeddings()

        vectorstore = Chroma(
            collection_name=coleccion,
            embedding_function=emb,
            persist_directory=indice_dir,
        )

        ids_existentes = vectorstore.get()["ids"]
        huella_guardada = (
            archivo_huella.read_text(encoding="utf-8").strip()
            if archivo_huella.exists()
            else ""
        )
        if ids_existentes and huella_guardada == huella_actual:
            return vectorstore, "indice_reutilizado"

        if ids_existentes:
            vectorstore.delete_collection()
            vectorstore = Chroma(
                collection_name=coleccion,
                embedding_function=emb,
                persist_directory=str(indice_path),
            )

        vectorstore.add_documents(documentos)
        archivo_huella.write_text(huella_actual, encoding="utf-8")

        return vectorstore, "indice_creado"

    except ErrorConfiguracionServicio:
        raise

    except Exception as exc:
        raise ErrorIndiceVectorial(
            f"No se pudo cargar el índice en " f"'{indice_dir}': {exc}"
        ) from exc


# ---------------------------------------------------------
# Extracción de respuestas
# ---------------------------------------------------------


def _extraer_texto(content) -> str:
    if isinstance(content, str):
        return content.strip()

    if isinstance(content, list):
        partes = []

        for bloque in content:
            if isinstance(bloque, str):
                partes.append(bloque)

            elif isinstance(bloque, dict) and bloque.get("type") == "text":
                partes.append(bloque.get("text", ""))

        return "".join(partes).strip()

    return str(content).strip()


def responder(
    pregunta: str,
    vectorstore=None,
    estado_indice: str | None = None,
    llm: ChatGoogleGenerativeAI | None = None,
    k: int = 2,
) -> dict:
    """Recupera contexto del índice generado y produce la respuesta RAG."""
    token = trace_id_var.set("trace-" + uuid.uuid4().hex[:8])
    auditoria: list[dict] = []

    try:
        evento(auditoria, "consulta_recibida", pregunta_len=len(pregunta))

        mensaje_incompleto = _mensaje_consulta_incompleta(pregunta)
        if mensaje_incompleto:
            evento(auditoria, "consulta_incompleta")
            return {
                "trace_id": trace_id_var.get(),
                "respuesta": mensaje_incompleto,
                "fuentes": [],
                "revision_humana_requerida": False,
                "auditoria": auditoria,
            }

        if vectorstore is None or estado_indice is None:
            vectorstore, estado_indice = cargar_indice()

        evento(auditoria, estado_indice)
        documentos = vectorstore.as_retriever(search_kwargs={"k": k}).invoke(pregunta)
        documentos = _documentos_relevantes_para_consulta(documentos, pregunta)
        evento(auditoria, "documentos_recuperados", n=len(documentos))

        limpios, descartados = filtrar_documentos_sospechosos(documentos)
        mensajes_no_disponibles = _mensajes_combinaciones_no_disponibles(pregunta)
        if descartados:
            evento(
                auditoria,
                "documentos_descartados",
                n=len(descartados),
                revision_humana_requerida=True,
            )

        if not limpios:
            evento(auditoria, "sin_contexto_confiable")
            respuesta = "\n".join(mensajes_no_disponibles) or SIN_CONTEXTO
            return {
                "trace_id": trace_id_var.get(),
                "respuesta": respuesta,
                "fuentes": [],
                "revision_humana_requerida": bool(descartados),
                "auditoria": auditoria,
            }

        fuentes = sorted(
            {
                documento.metadata.get("fuente", "")
                for documento in limpios
                if documento.metadata.get("fuente")
            }
        )

        if estado_indice == "modo_local_sin_api_key":
            evento(auditoria, "respuesta_modo_local")
            texto = (
                "Seg\u00fan la informaci\u00f3n disponible en el corpus local:\n\n"
                + _respuesta_local_ordenada(pregunta, limpios)
            )
        else:
            contexto = "\n\n".join(
                f"[{documento.metadata.get('fuente', '')}] " f"{documento.page_content}"
                for documento in limpios
            )
            prompt = (
                "Responde solo con la informacion solicitada: servicio, comuna, "
                "direccion y horario. Para ChileAtiende o IPS, incluye la "
                "entidad pagadora solo si aparece explicitamente en el contexto. "
                "No incluyas entidad pagadora para Fonasa ni Registro Civil. "
                "No incluyas metro cercano, distancias, coordenadas, mapas ni "
                "otros datos no solicitados, aunque aparezcan en el contexto. "
                "Incluye todos los servicios y comunas solicitados que esten "
                "respaldados por el contexto, con una respuesta separada para "
                "cada combinacion. No omitas un servicio porque ya respondiste "
                "otro. "
                "Responde �nicamente con base en el contexto entregado. "
                f"Si el contexto no contiene la respuesta, responde exactamente: "
                f'"{SIN_CONTEXTO}"\n\n'
                f"Contexto:\n{contexto}\n\n"
                f"Pregunta: {pregunta}"
            )
            mensaje = (llm or crear_llm()).invoke(prompt)
            texto = _extraer_texto(mensaje.content)
            usage = getattr(mensaje, "usage_metadata", None) or {}
            evento(
                auditoria,
                "consumo_llm",
                input_tokens=usage.get("input_tokens", 0),
                output_tokens=usage.get("output_tokens", 0),
            )

        if normalizar_texto(texto).rstrip(". ") == normalizar_texto(
            SIN_CONTEXTO
        ).rstrip(". "):
            fuentes = []
            evento(auditoria, "fuentes_vaciadas_sin_contexto")

        return {
            "trace_id": trace_id_var.get(),
            "respuesta": texto,
            "fuentes": fuentes,
            "revision_humana_requerida": bool(descartados),
            "auditoria": auditoria,
        }
    except ErrorIndiceVectorial:
        raise
    except Exception as exc:
        raise ErrorIndiceVectorial(f"No se pudo generar la respuesta: {exc}") from exc
    finally:
        trace_id_var.reset(token)


"""
def responder(pregunta):
    return cadena.ejecutar(pregunta)
"""

"""
def responder(
    pregunta: str,
    vectorstore,
    estado_indice: str,
    llm: ChatGoogleGenerativeAI | None = None,
    k: int = 2,
) -> dict:
    token = trace_id_var.set("trace-" + uuid.uuid4().hex[:8])

    auditoria: list[dict] = []

    try:
        evento(
            auditoria,
            "consulta_recibida",
            pregunta_len=len(pregunta),
        )

        evento(auditoria, estado_indice)

        try:
            documentos = vectorstore.as_retriever(search_kwargs={"k": k}).invoke(
                pregunta
            )

        except Exception as exc:
            raise ErrorIndiceVectorial(f"Error consultando el índice: {exc}") from exc

        evento(
            auditoria,
            "documentos_recuperados",
            n=len(documentos),
        )

        limpios, descartados = filtrar_documentos_sospechosos(documentos)

        if descartados:
            evento(
                auditoria,
                "documentos_descartados",
                n=len(descartados),
                revision_humana_requerida=True,
            )

        if not limpios:
            evento(auditoria, "sin_contexto_confiable")

            return {
                "trace_id": trace_id_var.get(),
                "respuesta": SIN_CONTEXTO,
                "fuentes": [],
                "revision_humana_requerida": bool(descartados),
                "auditoria": auditoria,
            }

        fuentes = sorted({documento.metadata["fuente"] for documento in limpios})

        # -------------------------------------------------
        # Modo local: no utiliza Gemini ni embeddings.
        # -------------------------------------------------

        if estado_indice == "modo_local_sin_api_key":
            evento(auditoria, "respuesta_modo_local")

            respuesta_local = (
                "Según la información disponible en el "
                "corpus local:\n\n"
                + "\n\n".join(documento.page_content for documento in limpios)
            )

            return {
                "trace_id": trace_id_var.get(),
                "respuesta": respuesta_local,
                "fuentes": fuentes,
                "revision_humana_requerida": bool(descartados),
                "auditoria": auditoria,
            }

        # -------------------------------------------------
        # Modo normal: Chroma + Gemini.
        # -------------------------------------------------

        contexto = "\n\n".join(
            f"[{documento.metadata['fuente']}] " f"{documento.page_content}"
            for documento in limpios
        )

        prompt = (
            "Responde únicamente con base en el contexto "
            "entregado. Si el contexto no contiene la "
            "respuesta, responde exactamente: "
            f'"{SIN_CONTEXTO}"\n\n'
            f"Contexto:\n{contexto}\n\n"
            f"Pregunta: {pregunta}"
        )

        modelo = llm or crear_llm()

        mensaje = modelo.invoke(prompt)

        texto_respuesta = _extraer_texto(mensaje.content)

        usage = (
            getattr(
                mensaje,
                "usage_metadata",
                None,
            )
            or {}
        )

        evento(
            auditoria,
            "consumo_llm",
            input_tokens=usage.get("input_tokens", 0),
            output_tokens=usage.get("output_tokens", 0),
        )

        return {
            "trace_id": trace_id_var.get(),
            "respuesta": texto_respuesta,
            "fuentes": fuentes,
            "revision_humana_requerida": bool(descartados),
            "auditoria": auditoria,
        }

    finally:
        trace_id_var.reset(token)
"""
