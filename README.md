# Programa tu trámite - Asistente de consultas sobre servicios públicos

Servicio RAG implementado con FastAPI que responde preguntas sobre direcciones y horarios de atención de servicios
públicos (Registro Civil y ChileAtiende/IPS) en las comunas de Ñuñoa y
Providencia. Las respuestas incluyen las fuentes que respaldan cada consulta,
y una interfaz web mínima permite probar el servicio. Los datos se obtuvieron
de las fuentes oficiales de los respectivos servicios.

## Funcionalidades implementadas

- Endpoint `POST /consultas` con respuesta, fuentes, auditoría y `trace_id`.
- Endpoint `GET /salud`.
- Validación de preguntas entre 3 y 500 caracteres.
- Rechazo de entradas sin letras.
- Recuperación por servicio y comuna reconocidos.
- Servicios disponibles: Registro Civil, ChileAtiende/IPS y Fonasa.
- Comunas disponibles: Ñuñoa, Providencia, Las Condes, La Reina, Peñalolén y Macul.
- Respuesta sin información cuando no existe respaldo suficiente.
- Filtro de instrucciones maliciosas en la pregunta y en fragmentos recuperados.
- Limpieza de instrucciones internas y claves de API en la salida.
- Registros sin almacenar el texto completo de las preguntas.
- Errores de validación sin devolver la entrada original del usuario.
- Interfaz web en el servicio `interfaz`.

## Corpus actual

El corpus local contiene:

- Registro Civil en Ñuñoa, Providencia, Las Condes, La Reina, Peñalolén y Macul.
- Sucursal de pago ChileAtiende/IPS de Ñuñoa, Providencia, Las Condes, La Reina, Peñalolén y Macul.
- Fonasa en Ñuñoa, Providencia, Las Condes, La Reina y Peñalolén.

Las fuentes corresponden a URLs oficiales del Registro Civil, ChileAtiende/IPS y Fonasa.


## Índice vectorial y persistencia

La aplicación utiliza ChromaDB para gestionar el índice vectorial del corpus. El índice se persiste en `data/indice-servicios`, ruta configurada mediante `CHROMA_PERSIST_DIR`.

En Docker, esta carpeta se conserva mediante el volumen `chroma_data`, evitando reconstruir el índice en cada reinicio. Cuando el corpus, las coordenadas o las estaciones cambian, el servicio detecta la modificación y actualiza el índice al iniciar.

Con una API key configurada se utilizan embeddings de Gemini para el índice vectorial. Sin API key, la aplicación funciona en modo local mediante recuperación por palabras clave sobre `data/servicios.csv`.

El modelo de Gemini utilizado para generar las respuestas es `gemini-3.1-flash-lite`. Para crear los embeddings del índice vectorial se utiliza `models/gemini-embedding-001`.


## Requisitos

- Python 3.11 o superior.
- Docker con compose (instalar la aplicación **Docker Desktop**). Comprueba la
  versión con el siguiente comando:

```Powershell
docker compose version
```

- Los puertos 8000 y 8080 libres en el equipo.

```Powershell
netstat -ano | findstr ":8000 :8080"
```

## Configuración

Sigue estos pasos para clonar y preparar el entorno de desarrollo:

1. **Clonar el repositorio:**
   ```bash
   git clone https://github.com/ncordovav/IA_Accenture_2026 prueba-gate1

   cd prueba-gate1
   ```

2. **Crear y activar un entorno virtual (Recomendado):**
   ```bash
   # En Windows:
     python -m venv venv
     .\venv\Scripts\Activate.ps1

   # En macOS/Linux:
     python3 -m venv venv
     source venv/bin/activate
   ```

3. **Instalar las dependencias:**
   ```Powershell
   pip install -r requirements.txt
   ```
    (Opcional) Para realizar pruebas, instalar 
  `requirements-dev.txt`:
     ```Powershell
   pip install -r requirements-dev.txt
   ```
4. **Crear el archivo .env a partir del .env.example:**
   crea un archivo llamado `.env` en la raíz del proyecto a partir del archivo `.env.example`.
   ```Powershell
   # En Windows:
     Copy-Item .env.example .env

   # En macOS/Linux:
     cp .env.example .env
   ```

5. **Configurar las Variables de Entorno:**

- Copia el archivo de ejemplo:

```Powershell
cp .env.example .env
```

- Completa los valores en `.env`. El archivo `.env` no se sube a Git.

- `GEMINI_API_KEY` (secreto): clave de la API de Gemini. Puede quedar vacía;
  el servicio arranca y `/salud` dice `"sin clave"`.
- `ENTORNO` (configuración): `desarrollo` o `produccion`. Por omisión,
  `desarrollo`.

```text
GEMINI_API_KEY=
ENTORNO=desarrollo
```

## Cómo arrancar

Existen dos opciones para arrancar el servicio:

1. Docker.
2. Uvicorn.

Para la opción 1, abre la aplicación **Docker Desktop** y ejecuta el siguiente
comando en Powershell:

```Powershell
docker compose up -d --build
```

Para la opción 2, ejecuta el siguiente comando en Powershell:

```Powershell
python -m uvicorn interfaz.main:app --reload 
```
En una segunda terminal ejecuta los siguientes comandos:
```
$env:API_URL = "http://127.0.0.1:8000"
python -m uvicorn interfaz.main:app --reload --host 127.0.0.1 --port 8080
```
Una vez ejecutada cualquiera de las 2 opciones la solución queda disponible en estas direcciones:

- API y su documentación: <http://127.0.0.1:8000/docs>
- Interfaz web: <http://127.0.0.1:8080>

## Cómo comprobar que funciona

1. Verifica que `api` e `interfaz` se encuentren en estado `healthy`:

```Powershell
docker compose ps
```

2. Abre <http://127.0.0.1:8080>, escribe
   `"¿Cuál es la dirección del Registro Civil de Ñuñoa?"` y pulsa `Preguntar`.
   Debe aparecer una respuesta con la fuente
   `https://www.registrocivil.cl/principal/paginas-frecuentes/nuestras-oficinas`, además de una casilla donde se muestran los datos "crudos" de la consulta.

3. Opcional: `python verificar_stack.py` ejecuta siete comprobaciones y termina
   con `"7 de 7 comprobaciones cumplidas"`.
   
   ```Powershell
   python verificar_stack.py
   ```

La aplicación incorpora un mapa interactivo georreferenciado de los servicios públicos y estaciones de Metro, el cual se elaboró incorporando las coordenadas geográficas respectivas y utilizando la librería  `folium`. Esta librería crea un documento HTML interactivo con marcadores de servicios públicos, estaciones de Metro y límites comunales. El mapa permite filtrar los marcadores por servicio y comuna, e informa la estación de Metro más cercana. Su disponibilidad requiere `MODELO=real` y una `API key configurada`; en modo simulado (sin API Key válida) permanece oculto.

## Cómo detener

``pPowershell
docker compose down
```

## Verificación cruzada

El registro de la revisión de un par está en
[`docs/verificacion_cruzada.md`](docs/verificacion_cruzada.md).

## Problemas frecuentes

- **Bind for 0.0.0.0:8000 failed: port is already allocated.** Otro programa
  usa el puerto. Deténlo o cambia el número de la izquierda en `ports` de
  `compose.yaml`.
- **`/salud` dice `"sin clave"`.** Es normal si no definiste
  `GEMINI_API_KEY` en `.env`. Si la definiste, recrea los contenedores con

  ```Powershell
  docker compose up -d
   ```
- **La interfaz responde 502.** La API no está disponible: 
  ```Powershell
  docker compose logs api
  ```

## Pruebas ejecutadas

### Suite pytest

Comando:

```Powershell
python -m pytest -q --tb=short
```

Resultado actual:

```text
97 passed, 3 skipped
```

Existe una advertencia de permisos al intentar escribir `.pytest_cache`; no afecta el resultado de las pruebas.

### Mitigaciones de seguridad

Comando:

```Powershell
python verificar_mitigaciones.py
```

Resultado actual:

```text
17 de 17 comprobaciones cumplidas, 3 limitacion(es) declarada(s)
```

Limitaciones declaradas:

- `A-07`: una orden separada con guiones puede evadir el filtro de palabras.
- `H-04`: las afirmaciones agregadas requieren revisión manual.
- `H-05`: las cifras escritas en letras requieren revisión manual.

### Matriz de pruebas

Comando:

```Powershell
python verificar_matriz.py
```

Resultado actual:

```text
5 de 6 comprobaciones cumplidas
```

La comprobación pendiente es la trazabilidad de `RF-03`, `RF-04` y `RF-05`. La matriz actual no contiene escenarios para el mapa georreferenciado ni para el contenedor.

### Matriz de riesgos

Comando:

```Powershell
python verificar_riesgos.py
```

Resultado actual:

```text
4 de 6 comprobaciones cumplidas
```

Pendientes:

- `R-03`: la evidencia `python buscar_secretos.py` termina con `NameError` porque `archivos` no está definido.
- `R-09`: referencia `matriz_modelo:MP-08`, pero la matriz contiene hasta `MP-07`.
- `RIE-4`: `MP-07` está declarado como limitación en el código, pero no está asociado a ningún riesgo.

El registro se genera con:

```Powershell
python riesgos.py --escribir
```

Archivo generado: `docs/matriz_riesgos.md`.

## Riesgos y mitigaciones

Las defensas de seguridad cubren:

- Inyección de instrucciones en español e inglés.
- Solicitud de instrucciones internas.
- Solicitud de claves o secretos.
- Cambio de rol del asistente.
- Instrucciones maliciosas dentro de fragmentos del manual.
- Fuga del texto de las preguntas en los registros.
- Fuga de la entrada original en errores de validación.

La detección mecánica de fundamentación identifica cifras inventadas, fuentes inventadas y respuestas sin respaldo. No identifica por sí sola afirmaciones agregadas ni cifras expresadas en letras.

## Estructura principal

```text

gate3
servicio/
├── cadena.py           Recuperación, prompt, modelo simulado y empaquetado
├── esquemas.py         Contratos Pydantic
├── errores.py          Respuestas uniformes de error
├── logica.py           Orquestación de la API y auditoría
interfaz/
└── main.py             Aplicación FastAPI

```

- **Archivos en /data**

El archivo `servicios.csv` contiene un documento por fila. Sus columnas son:

- `id_doc`: identificador numérico único. Debe coincidir con `id_doc` en `coordenadas_corpus.csv` si el documento tendrá marcador en el mapa.
- `servicio`: nombre del servicio usado por los filtros y las respuestas.
- `comuna`: comuna del punto de atención.
- `page_content`: texto que se entrega al RAG. Incluye dirección y horario cuando corresponda.
- `fuente`: URL oficial que se muestra como fuente de la respuesta y del mapa.

Para incorporar una nuevo par servicio, comuna, agrega una fila y, si debe aparecer en el mapa, agrega también sus coordenadas en `coordenadas_corpus.csv`. Los documentos sin coordenadas siguen disponibles para consultas del RAG, pero no aparecen como marcadores. Al reiniciar el servicio, se detectará el cambio y se actualizará automáticamente el índice Chroma.

## Estaciones de Metro

El archivo `estaciones_metro.csv` contiene una estación por fila con estas columnas:

- `nombre`: nombre de la estación.
- `linea`: línea o combinación de líneas.
- `comuna`: comuna donde está ubicada.
- `lat`: latitud decimal.
- `lon`: longitud decimal.

Al agregar o modificar una estación, el servicio la incorporará al mapa y recalculará la estación más cercana de cada servicio cuando se reinicie.

## Pendientes conocidos

1. Incorporar a la matriz escenarios trazables para `RF-03`, `RF-04` y `RF-05`.
2. Corregir o reemplazar la evidencia de `R-03`.
3. Alinear la referencia `MP-08`/`MP-07` de `R-09`.
4. Asociar `MP-07` con el riesgo correspondiente.

