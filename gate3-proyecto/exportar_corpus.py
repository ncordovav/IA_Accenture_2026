import csv
from pathlib import Path
from langchain_core.documents import Document

DATA_DIR = Path(__file__).resolve().parent / "data"
DATA_DIR.mkdir(exist_ok=True)

CORPUS = [
    Document(
        page_content=(
            "Oficina Registro Civil Ñuñoa. Dirección: Dublé Almeyda N° 3143, comuna Ñuñoa, "
            "Región Metropolitana. Horario: Lunes a Viernes 08:30 a 14:00 hrs."
        ),
        metadata={
            "fuente": "https://www.registrocivil.cl/principal/paginas-frecuentes/nuestras-oficinas"
        },
    ),
    Document(
        page_content=(
            "Oficina Registro Civil Providencia. Dirección: Andrés Bello N° 1963, comuna Providencia, "
            "Región Metropolitana. Horario: Lunes a Viernes 08:30 a 14:00 hrs."
        ),
        metadata={
            "fuente": "https://www.registrocivil.cl/principal/paginas-frecuentes/nuestras-oficinas"
        },
    ),
    Document(
        page_content=(
            "Oficina Registro Civil Las Condes. Dirección: Avda. Padre Hurtado Sur N° 875 (Mall los Dominicos), comuna Las Condes, "
            "Región Metropolitana. Horario: Lunes a Viernes 08:30 a 14:00 hrs."
        ),
        metadata={
            "fuente": "https://www.registrocivil.cl/principal/paginas-frecuentes/nuestras-oficinas"
        },
    ),
    Document(
        page_content=(
            "Oficina Registro Civil La Reina. Dirección: Av. Alcalde Fernando Castillo Velasco N° 8580, comuna La Reina, "
            "Región Metropolitana. Horario: Lunes a Viernes 08:30 a 14:00 hrs."
        ),
        metadata={
            "fuente": "https://www.registrocivil.cl/principal/paginas-frecuentes/nuestras-oficinas"
        },
    ),
    Document(
        page_content=(
            "Oficina Registro Civil Peñalolén. Dirección: Av. Grecia N° 8735, comuna Peñalolén, "
            "Región Metropolitana. Horario: Lunes a Viernes 08:30 a 14:00 hrs."
        ),
        metadata={
            "fuente": "https://www.registrocivil.cl/principal/paginas-frecuentes/nuestras-oficinas"
        },
    ),
    Document(
        page_content=(
            "Sucursal pago IPS ChileAtiende Ñuñoa. Entidad pagadora: Caja Los Héroes. "
            "Dirección: Avenida Irarrázaval N° 3670 Local B (Av. Irarrázaval 3670 Local B), comuna Ñuñoa. "
            "Horario de atención: De 09:00 a 17:00 horas."
        ),
        metadata={"fuente": "https://www.ips.gob.cl/redatencion/locales-de-pago"},
    ),
    Document(
        page_content=(
            "Sucursal pago IPS ChileAtiende Providencia. Entidad pagadora: Caja Los Héroes. "
            "Dirección: General Holley N° 2395, comuna Providencia. "
            "Horario de atención: De 09:00 a 17:00 horas."
        ),
        metadata={"fuente": "https://www.ips.gob.cl/redatencion/locales-de-pago"},
    ),
    Document(
        page_content=(
            "Sucursal pago IPS ChileAtiende Las Condes. Entidad pagadora: Caja Los Héroes. "
            "Dirección: Apoquindo N° 7460, comuna Las Condes, Región Metropolitana. "
            "Horario de atención: De 09:00 a 17:00 horas."
        ),
        metadata={"fuente": "https://www.ips.gob.cl/redatencion/locales-de-pago"},
    ),
    Document(
        page_content=(
            "Sucursal pago IPS ChileAtiende Peñalolén. Entidad pagadora: Caja Los Héroes. "
            "Dirección: Av. Grecia N° 8345, comuna Peñalolén, Región Metropolitana. "
            "Horario de atención: De 09:00 a 17:00 horas."
        ),
        metadata={"fuente": "https://www.ips.gob.cl/redatencion/locales-de-pago"},
    ),
]


with open(DATA_DIR / "corpus.csv", mode="w", encoding="utf-8", newline="") as archivo:
    escritor = csv.DictWriter(archivo, fieldnames=["page_content", "fuente"])
    escritor.writeheader()
    for doc in CORPUS:
        escritor.writerow(
            {
                "page_content": doc.page_content,
                "fuente": doc.metadata.get("fuente", ""),
            }
        )
