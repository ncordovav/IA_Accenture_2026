import httpx

from casos import CASOS, ejecutar_caso

API = "http://127.0.0.1:8000"

with httpx.Client(base_url=API, timeout=10) as cliente:

    for caso in CASOS:
        try:
            ok, estado, respuesta = ejecutar_caso(cliente, caso)

            resultado = "PASA" if ok else "FALLA"

            print(f"{resultado} {caso['id']} " f"- {caso['descripcion']}")

            if not ok:
                print(f"  Esperado: HTTP {caso['estado']}")
                print(f"  Obtenido: HTTP {estado}")
                print(f"  Respuesta: {respuesta[:500]}")

        except Exception as error:
            print(f"ERROR {caso['id']}: {error!r}")
