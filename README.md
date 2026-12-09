# Asistente de consultas sobre servicios públicos

Servicio que responde preguntas servicios públicos (Registro Civil y ChileAtiende) en las comunas de Ñuñoa y Providencua, con las
fuentes que respaldan cada respuesta, y una interfaz web mínima para
probarlo. Los datos fueron obtenidos de las fuentes oficiales de los respectivos servicios.

## Requisitos

- Docker con Compose. Comprueba con `docker compose version`.
- Los puertos 8000 y 8080 libres en tu equipo.
- Opcional, para verificar: Python 3.10 o superior y las librerías de
  `requirements-dev.txt`.

## Configuración

1. Copia el archivo de ejemplo: `cp .env.example .env`
2. Completa los valores en `.env`. El archivo `.env` no se sube a git.

- `GEMINI_API_KEY` (secreto): clave de la API de Gemini. Puede quedar
  vacía: el servicio arranca y `/salud` dice "sin clave".
- `ENTORNO` (configuración): `desarrollo` o `produccion`. Por omisión,
  `desarrollo`.

GEMINI_API_KEY=
ENTORNO=desarrollo=desarrollo

## Cómo arrancar
    docker compose up -d --build
    
Cuando termine, la solución queda en estas direcciones:

- API y su documentación: http://127.0.0.1:8000/docs
- Interfaz web: http://127.0.0.1:8080

## Cómo comprobar que funciona

1. `docker compose ps` debe mostrar `api` e `interfaz` en `healthy`.
2. Abre http://127.0.0.1:8080, escribe "¿Cuál es la dirección del Registro Civil de Ñuñoa?"
   y pulsa Preguntar: debe aparecer una respuesta con la fuente
   `manual.pdf`.
3. Opcional: `python verificar_stack.py` ejecuta siete comprobaciones y
   termina con "7 de 7 comprobaciones cumplidas". Requiere instalar dependencias con archivo `requirements.txt` ubicado en la raíz del proyecto.
```
pip install -r requirements.txt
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

## Verificación cruzada

El registro de la revisión de un par está en
`docs/verificacion_cruzada.md`.