from importlib.metadata import PackageNotFoundError, version

for paquete in ("fastapi", "uvicorn", "pydantic", "httpx2"):
    try:
        print(paquete, version(paquete))
    except PackageNotFoundError:
        raise SystemExit(f"Falta {paquete}. Ejecuta: pip install -r requirements.txt")

from fastapi import FastAPI
from pydantic import BaseModel

print("Importaciones correctas")
