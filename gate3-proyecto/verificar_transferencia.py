"""Verifica el registro de la prueba de transferencia.
 
Uso:
    python verificar_transferencia.py
Se ejecuta desde la raiz del repositorio.
"""
 
import re
import sys
import textwrap
from pathlib import Path
 
import registrar_transferencia as reg
import transferencia as t
 
CAMPOS = ("id", "pasada", "momento", "que_paso", "pregunto",
          "causa", "arreglo", "estado")
HUELLA = re.compile(r"Huella del registro: ([0-9a-f]{12})")
 
 
def estructura():
    problemas, vistos = [], set()
    for o in t.OBSERVACIONES:
        falta = [c for c in CAMPOS if c not in o]
        if falta:
            problemas.append(f"{o.get('id', '?')}: faltan {falta}")
            continue
        if o["id"] in vistos:
            problemas.append(f"{o['id']} repetido")
        vistos.add(o["id"])
        if o["causa"] not in t.CAUSAS:
            problemas.append(f"{o['id']}: causa {o['causa']!r}")
        if o["estado"] not in t.ESTADOS:
            problemas.append(f"{o['id']}: estado {o['estado']!r}")
    if not t.OBSERVACIONES:
        problemas.append("no hay observaciones")
    if problemas:
        return False, "; ".join(problemas)
    return True, f"{len(t.OBSERVACIONES)} observaciones completas"
 
 
def meta_cumplida():
    ultima = t.PASADAS[-1]
    if reg.cumple(ultima):
        return True, (
            f"la pasada {ultima['numero']} llego en "
            f"{ultima['minutos']} min y sin preguntas"
        )
    return False, (
        f"la ultima pasada tardo {ultima['minutos']} min con "
        f"{ultima['preguntas_al_autor']} preguntas"
    )
 
 
def preguntas_coherentes():
    malos = []
    for p in t.PASADAS:
        contadas = sum(
            o["pregunto"] for o in t.OBSERVACIONES
            if o["pasada"] == p["numero"]
        )
        if contadas != p["preguntas_al_autor"]:
            malos.append(
                f"pasada {p['numero']}: dice "
                f"{p['preguntas_al_autor']} y las observaciones "
                f"suman {contadas}"
            )
    if malos:
        return False, "; ".join(malos)
    return True, "las preguntas de cada pasada coinciden"


def arreglos_aplicados():
    malos, vistos = [], 0
    for o in t.OBSERVACIONES:
        if o["causa"] == "producto":
            continue
        archivo, clave = o.get("verificacion", (None, None))
        if not archivo:
            malos.append(f"{o['id']}: sin verificacion")
            continue
        vistos += 1
        ruta = Path(archivo)
        if not ruta.is_file():
            malos.append(f"{o['id']}: no existe {archivo}")
        elif clave not in ruta.read_text(encoding="utf-8"):
            malos.append(f"{o['id']}: {archivo} no dice {clave!r}")
    if malos:
        return False, "; ".join(malos)
    return True, f"{vistos} arreglos aparecen donde se dijo"
 
 
def productos_declarados():
    malos = []
    for o in t.OBSERVACIONES:
        if o["causa"] != "producto":
            continue
        if not re.fullmatch(r"LIM-\d{2}", o.get("ref", "")):
            malos.append(f"{o['id']}: sin limitacion LIM-xx")
        if o["estado"] != "declarada":
            malos.append(f"{o['id']}: debe quedar declarada")
    if malos:
        return False, "; ".join(malos)
    return True, "lo que es del producto se declara como limitacion"

def registro_vigente():
    try:
        texto = reg.REGISTRO.read_text(encoding="utf-8")
    except OSError:
        return False, f"no existe {reg.REGISTRO}"
    m = HUELLA.search(texto)
    if not m:
        return False, "el registro no trae huella"
    if m.group(1) != reg.huella():
        actual = reg.huella()
        return False, f"huella {m.group(1)}, el registro es {actual}"
    return True, f"registro {m.group(1)}"
 
 
def main():
    comprobaciones = [
        ("TRA-1", "estructura", estructura()),
        ("TRA-2", "meta cumplida", meta_cumplida()),
        ("TRA-3", "preguntas", preguntas_coherentes()),
        ("TRA-4", "arreglos aplicados", arreglos_aplicados()),
        ("TRA-5", "producto declarado", productos_declarados()),
        ("TRA-6", "registro vigente", registro_vigente()),
    ]
    cumplidas = 0
    for id_, nombre, (ok, evidencia) in comprobaciones:
        cumplidas += ok
        marca = "PASA " if ok else "FALLA"
        linea = f"{marca} {id_} {nombre} -> {evidencia}"
        print(textwrap.fill(linea, 70, subsequent_indent="      "))
    total = len(comprobaciones)
    print(f"\n{cumplidas} de {total} comprobaciones cumplidas")
    return 0 if cumplidas == total else 1

if __name__ == "__main__":
    sys.exit(main())