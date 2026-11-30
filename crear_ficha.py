import os

RUTA = "docs/ficha_diseno_funcional.md"

ESQUELETO = """
 
# Ficha de Diseño Funcional
 
## 1. Problema de negocio
**Quién tiene el problema:** Personas que necesitan realizar trámites o cobros presenciales en oficinas de servicios públicos (como Registro Civil, sucursales de pago ChileAtiende y Fonasa) en comunas de la Región Metropolitana. El enfoque principal es en adultos mayores, personas con movilidad reducida y/o quienes se encuentren de paso por Santiago por distintos motivos.

**Qué pasa hoy:** La información sobre sucursales, direcciones, horarios, entidades pagadoras y estaciones de Metro cercanas se encuentra dispersa en distintas fuentes oficiales o listados estáticos, sin consolidarse en un único punto de consulta claro ni visualizable en conjunto. Quien busca una oficina debe revisar varias páginas, interpretar ubicaciones por separado y calcular por su cuenta cómo llegar o qué estación de Metro le queda más próxima, lo que aumenta el riesgo de acudir a una sede equivocada, fuera de horario o con traslados poco prácticos.

**Cuánto cuesta (estimación):** Se estima que un desplazamiento innecesario o mal planificado por la ciudad implica al menos 30 a 90 minutos adicionales de traslado, costos de pasajes o combustible (estimados entre $1.500 y $6.000 CLP por trayecto según medio y distancia) y eventual pérdida de tiempo laboral o trámites reprogramados. 

**Qué resultado se espera:** Que cualquier persona pueda encontrar en segundos la oficina correspondiente según servicio y comuna, verificar horarios y datos clave, ubicarla visualmente junto a las estaciones de Metro cercanas y planificar su visita con información confiable, reduciendo errores de traslado y tiempos de consulta.

## 2. Requerimientos y alcance (MVP)
### Requerimientos funcionales

- RF-01: Endpoint de consulta con respuesta y fuentes

- RF-02: Recuperación con citas desde el indice persistido.

- RF-03: Enriquecimiento de corpus con coordenadas geográficas asociadas a direcciones.

- RF-04: Generación de mapa interactivo asociado a ubicación de servicios y estaciones de Metro.

- RF-05: Contenedor que levanta el servicio con un comando.

### Requerimientos no funcionales

- RNF-01: La generación del mapa interactivo debe completarse en menos de 30 segundos en ejecución local estándar.

- RNF-02: El 100% de los servicios debe mostrar en su ventana emergente del mapa interactivo al menos nombre, comuna y dirección junto con la estación de Metro más cercana.

### Alcance
Imprescindible: RF-01, RF-02, RF-03, RF-04.

Deseable:

- RF-06: Interfaz web con login e historial.

Fuera de alcance: 

- RF-07: Inclusión de otros servicios públicos.

- RF-08: Integración con sistema RED (microbuses).

- RF-09: Soporte multilingüe del modelo.


## 3. Arquitectura de la solución:

El diseño general del sistema y el flujo entre componentes se documentan en `docs/diagrama_arquitectura.png`.

- **Modelo:** Gemini mediante API, con la clave en el archivo `.env`.

- **Vector store:** Chroma persistido en la carpeta `indice/`.

- **Orquestación:** Recuperación, filtro de inyección, generación con citas y elaboración de mapa interactivo.

- **Exposición:** Servicio FastAPI con un endpoint de consulta.

- **Empaquetado:** Imagen Docker con el índice montado como volumen.

## 4. Criterios de aceptación
[PENDIENTE: se completa en el Bloque 34]

## 5. Plan de construcción por hitos
[PENDIENTE: se completa en el Bloque 34]
"""

if os.path.exists(RUTA):
    raise SystemExit(f"{RUTA} ya existe: no se sobrescribe para no perder tu trabajo.")
os.makedirs("docs", exist_ok=True)
with open(RUTA, "w", encoding="utf-8") as archivo:
    archivo.write(ESQUELETO)
print("Ficha creada en", RUTA)
