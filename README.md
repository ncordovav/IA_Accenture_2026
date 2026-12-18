# Asistente de consultas sobre servicios públicos

Servicio RAG implementado con FastAPI que responde preguntas servicios públicos (Registro Civil y ChileAtiende/IPS) en las comunas de Ñuñoa y Providencia, con las fuentes que respaldan cada respuesta, y una interfaz web mínima para probarlo. Los datos fueron obtenidos de las fuentes oficiales de los respectivos servicios.

## Estructura del repositorio

- `servicio/`: la API (rutas, contratos, cadena de respuesta,
  seguridad, configuración).
- `interfaz/`: la página web y su contenedor.
- `tests/`: pruebas parciales y por HTTP.
- `docs/`: fichas, matrices y registros del proyecto.
- `verificar_*.py`: comprobaciones ejecutables de cada entrega.
- `compose.yaml` y `Dockerfile`: cómo se construye y se levanta.

## Requisitos

- Python 3.11 o superior 
- Docker con Compose. Comprueba con `docker compose version`.
- Los puertos 8000 y 8080 libres en tu equipo.
- Opcional, para verificar: las librerías de
  `requirements-dev.txt`.

## Configuración

1. Copia el archivo de ejemplo `env.example` a `env`: 

```
cp .env.example .env
```

2. Completa los valores en `.env`. El archivo `.env` no se sube a git.

- `GEMINI_API_KEY` (secreto): clave de la API de Gemini. Puede quedar
  vacía: el servicio arranca y `/salud` dice "sin clave".
- `ENTORNO` (configuración): `desarrollo` o `produccion`. Por omisión,
  `desarrollo`.

- `MODELO` (configuración): `simulado`, `real` o `respaldo`. Por omisión, `simulado`,
  que permite ejecutar el servicio sin una clave ni conexión externa.
- `PERMITIR_RESPALDO` (configuración): `0` o `1`. Por omision, `0`; usa `1`
  solo si se desea permitir el respaldo cuando el modelo real no está disponible.

```
GEMINI_API_KEY=
ENTORNO=desarrollo
```

## Instalación para desarrollo

Solo hace falta para ejecutar las pruebas o arrancar el servicio sin
Docker. 

1. **Ubícate en la carpeta del proyecto dentro del repositorio:**
   ```bash
   cd repositorio-raiz/gate3-proyecto
   ```

2. **Crea y activa un entorno virtual (recomendado):**
   ```bash
   # En Windows (PowerShell):
   python -m venv venv
   .\venv\Scripts\Activate.ps1

   # En macOS / Linux:
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Instala las dependencias:**
   ```bash
   pip install -r requirements-dev.txt
   ```
   *(Asegúrate de que `requirements-dev.txt` incluya `langchain-core`, `langchain-chroma`, `langchain-google-genai` y `langgraph`, además de `pytest` si correrás las pruebas).*


## Cómo arrancar

Con Docker:

```
docker compose up -d --build
```
Para arrancar sin Docker:

```
python -m uvicorn servicio.main:app --port 8000 
```
Cuando termine, la solución queda en estas direcciones:

- API y su documentación: http://127.0.0.1:8000/docs
- Interfaz web: http://127.0.0.1:8080

## Cómo comprobar que funciona

1. `docker compose ps` debe mostrar `api` e `interfaz` en `healthy`.
2. Abre http://127.0.0.1:8080, escribe "¿Cuál es la dirección del Registro Civil de Ñuñoa?"
   y pulsa Preguntar: debe aparecer una respuesta con la fuente
   `https://www.registrocivil.cl/principal/paginas-frecuentes/nuestras-oficinas`.
3. Desde la terminal, `curl http://127.0.0.1:8000/salud` debe devolver
   `"estado":"ok"`. Con `MODELO=simulado`, el modelo activo es el
   simulado.
4. Opcional: `python verificar_stack.py` ejecuta siete comprobaciones y
   termina con "7 de 7 comprobaciones cumplidas". Requiere instalar dependencias con archivo `requirements-dev.txt` ubicado en la raíz del proyecto.
```
pip install -r requirements-dev.txt
```

## Cómo detener
    docker compose down
    
## Problemas frecuentes

- **Bind for 0.0.0.0:8000 failed: port is already allocated.** Otro
  programa usa el puerto. Detenlo o cambia el número de la izquierda en
  `ports` de `compose.yaml`.
- **`/salud` dice "sin clave".** Es normal si no definiste
  GEMINI_API_KEY en `.env`. Si la definiste, recrea los contenedores con
  `docker compose up -d`.
- **La interfaz responde 502.** La API no está disponible: mira
  `docker compose logs api`.

## Decisiones técnicas

- **Recuperación por palabras clave, sin embeddings.** El manual es
  pequeño y se quiere un resultado repetible, sin red ni claves. El
  costo está en las limitaciones: no distingue el sentido.
- **Modelo simulado por omisión.** Las pruebas y la demostración no
  dependen de un servicio externo. El modelo por omisión es `MODELO=simulado` y es el que posibilita trabajar en modo local (sin conexión). El modelo real se activa con `MODELO=real` y, si falta, el servicio falla a la vista (503) en vez de contestar con otro sin avisar. El respaldo solo existe si se permite con `PERMITIR_RESPALDO=1`.
- **Un contrato en cada borde.** La entrada se valida con pydantic y los
  errores tienen siempre la misma forma, sin repetir lo que envió quien
  consulta.
- **Defensa en capas, no solo un prompt.** Un filtro revisa la entrada,
  otro los fragmentos recuperados y otro la salida; además se descarta
  la respuesta que no se apoya en las fuentes oficiales de cada servicio. Los registros guardan
  longitudes y conteos, nunca el texto de la pregunta.
- **Dos contenedores.** La interfaz solo llama a la API y no tiene
  acceso al modelo ni a la clave.

## Estructura del repositorio

- `servicio/`: la API (rutas, contratos, cadena de respuesta,
  seguridad, configuración).
- `interfaz/`: la página web y su contenedor.
- `tests/`: pruebas parciales y por HTTP.
- `docs/`: fichas, matrices y registros del proyecto.
- `verificar_*.py`: comprobaciones ejecutables de cada entrega.
- `compose.yaml` y `Dockerfile`: cómo se construye y se levanta.

## Limitaciones

- Se definió trabajar con un cluster comunal compuesto por 2 comunas limítrofes de la Región Metropolitana.
- Se definió una red mínima de servicios por comuna, compuesta por 1 oficina de Registro Civil, 1 sucursal de pago de ChileAtiende/IPS y 1 de Fonasa.
- Si bien se considera la integración con la red Metro, para una mejor visualización del mapa georreferenciado se integran solo las 2 estaciones más cercanas a cada servicio.
- La API no considera la integración con información de recorridos del sistema RED (microbuses).

## Pruebas

Las pruebas se pueden ejecutar desde la carpeta raíz del proyecto.

### Suite automatizada

Ejecuta las pruebas unitarias y de integración con:

```powershell
python -m pytest -q --tb=short
```

Resultado registrado: `97 passed, 3 skipped`.

### Pruebas parciales aisladas

Las pruebas de componentes se encuentran en `tests/parciales/`. Verifica que
el plan esté completo, que las pruebas sean aisladas, que pasen y que detecten
los defectos introducidos mediante:

```powershell
python verificar_parciales.py
```

### Matriz de escenarios

La matriz cubre consultas válidas, entradas inválidas y casos de borde. Se
puede ejecutar en memoria, sin levantar la API:

```powershell
python ejecutar_matriz.py --escribir
```

El registro se guarda en `docs/matriz_pruebas.md`. La ejecución registrada
obtuvo `5 de 5` escenarios cumplidos.

### Verificación del stack con Docker

Con Docker disponible, comprueba la configuración, el estado saludable de la
API y la interfaz, los casos HTTP y el apagado limpio:

```powershell
python verificar_stack.py
```

La verificación completa corresponde a `7 de 7 comprobaciones cumplidas`.
