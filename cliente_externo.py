import sys
import httpx2
from casos import CASOS, ejecutar_caso


def main(base_url):
    # Health Check previo antes de ejecutar todos los casos
    with httpx2.Client(base_url=base_url, timeout=5) as chk:
        res = chk.get("/salud")
        if res.status_code != 200:
            print(f"El servicio respondió con estado {res.status_code} en /salud.")
            return False
    cumplidos = 0

    # Se corrige el timeout a 30 segundos para los casos de prueba, ya que algunos pueden tardar más de 5 segundos en responder.
    # with httpx2.Client(base_url=base_url, timeout=10) as cliente:
    with httpx2.Client(base_url=base_url, timeout=30) as cliente:
        for caso in CASOS:
            ###########################################
            print(f"Ejecutando {caso['id']} {caso['metodo']} {caso['ruta']}...")
            ###########################################

            ok, estado, _ = ejecutar_caso(cliente, caso)
            veredicto = "PASA " if ok else "FALLA"
            print(
                f"{veredicto} {caso['id']} {caso['metodo']} "
                f"{caso['ruta']} -> esperado {caso['estado']}, "
                f"obtenido {estado}"
            )
            cumplidos += 1 if ok else 0
    print(f"\n{cumplidos} de {len(CASOS)} casos cumplidos")
    return cumplidos == len(CASOS)


if __name__ == "__main__":
    base = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000"
    try:
        resultado = main(base)
    except httpx2.ConnectError:
        sys.exit(f"No se pudo conectar a {base}. Arranca el servicio.")
    sys.exit(0 if resultado else 1)
