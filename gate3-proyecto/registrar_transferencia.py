"""Escribe docs/prueba_transferencia.md desde transferencia.py.
 
Uso:
    python registrar_transferencia.py            # resumen
    python registrar_transferencia.py --escribir # escribe el registro
Se ejecuta desde la raiz del repositorio.
"""
 
import hashlib
import json
import sys
from datetime import date
from pathlib import Path
 
import transferencia as t
 
REGISTRO = Path("docs/prueba_transferencia.md")
 
 
def huella():
    datos = {
        "lector": t.LECTOR,
        "pasadas": t.PASADAS,
        "observaciones": t.OBSERVACIONES,
    }
    texto = json.dumps(datos, sort_keys=True, ensure_ascii=True)
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()[:12]
 
 
def cumple(pasada):
    return (
        pasada["llego_a_respuesta"]
        and pasada["minutos"] <= t.META["minutos"]
        and pasada["preguntas_al_autor"] <= t.META["preguntas"]
    )
 
 
def resumen():
    lineas = []
    for p in t.PASADAS:
        veredicto = "cumple la meta" if cumple(p) else "no cumple"
        lineas.append(
            f"pasada {p['numero']}: {p['minutos']} min, "
            f"{p['preguntas_al_autor']} preguntas, {veredicto}"
        )
    estados = [o["estado"] for o in t.OBSERVACIONES]
    resueltas = estados.count("resuelta")
    declaradas = len(estados) - resueltas
    lineas.append(
        f"{len(t.OBSERVACIONES)} observaciones: {resueltas} "
        f"resueltas, {declaradas} declaradas"
    )
    return lineas
 
 
def escribir_registro():
    lineas = [
        "# Prueba de transferencia",
        "",
        f"Fecha: {date.today().isoformat()}",
        f"Lector: {t.LECTOR}",
        "Meta: llegar a la primera respuesta en "
        f"{t.META['minutos']} minutos o menos y sin preguntas.",
        f"Huella del registro: {huella()}",
        "",
        "## Pasadas",
        "",
        "| Pasada | Minutos | Preguntas al autor | Resultado |",
        "|--------|---------|--------------------|-----------|",
    ]
    for p in t.PASADAS:
        veredicto = "cumple" if cumple(p) else "no cumple"
        lineas.append(
            f"| {p['numero']} | {p['minutos']} | "
            f"{p['preguntas_al_autor']} | {veredicto} |"
        )
    lineas += [
        "",
        "## Observaciones",
        "",
        "| ID | Pasada | Momento | Que paso | Causa | Arreglo "
        "| Estado |",
        "|----|--------|---------|----------|-------|---------"
        "|--------|",
    ]
    for o in t.OBSERVACIONES:
        lineas.append(
            f"| {o['id']} | {o['pasada']} | {o['momento']} | "
            f"{o['que_paso']} | {o['causa']} | {o['arreglo']} | "
            f"{o['estado']} |"
        )
    REGISTRO.parent.mkdir(exist_ok=True)
    REGISTRO.write_text("\n".join(lineas) + "\n", encoding="utf-8")
 
 
def main(argumentos):
    for linea in resumen():
        print(linea)
    if "--escribir" in argumentos:
        escribir_registro()
        print(f"registro escrito en {REGISTRO}")
    return 0
 
 
if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))