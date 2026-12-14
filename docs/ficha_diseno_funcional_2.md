# Ficha de Diseño Funcional

## 1. Problema de negocio
**Quién tiene el problema:** Personas que necesitan realizar trámites o cobros presenciales en oficinas de servicios públicos (como Registro Civil, sucursales de pago ChileAtiende, Fonasa, etc.) en comunas de la Región Metropolitana. El enfoque principal es en adultos mayores, personas con movilidad reducida y/o quienes se encuentren de paso por Santiago por distintos motivos.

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

- RNF-02: La totalidad de las oficinas debe mostrar en su ventana emergente del mapa interactivo al menos nombre, comuna y dirección junto con la estación de Metro más cercana.

### Alcance
**Imprescindible:** RF-01, RF-02, RF-03, RF-04.

**Deseable:**



**Fuera de alcance:** 

- RF-06: Interfaz web con login e historial.

- RF-07: Inclusión de otros servicios públicos.

- RF-08: Integración con sistema RED (microbuses).

- RF-09: Soporte multilingüe del modelo.


## 3. Arquitectura de la solución:

El diseño general del sistema y el flujo entre componentes se documentan en _docs/diagrama_arquitectura.png_.

- **Modelo:** Se utiliza **`gemini-3.1-flash-lite`** con temperatura 0 para generar respuestas deterministas y **`models/gemini-embedding-001`** para generar los embeddings del corpus.

- **Vector store:** Se emplea **`ChromaDB`** persistido en `./chroma_servicios_publicos` con limpieza previa del directorio antes de cada reindexación para evitar registros duplicados.

- **Orquestación:** El flujo se coordina en Python con **`LangChain`**, enriqueciendo cada documento con coordenadas desde `coordenadas_corpus.csv` y con la estación de Metro más cercana calculada mediante la fórmula de Haversine.

- **Exposición:** Los resultados se entregan mediante consultas en lenguaje natural respaldadas por el índice vectorial y un mapa interactivo HTML generado con **`Folium`**, teselas de **`Geoapify`**, ventanas emergentes (`popup`) y filtros por servicio y comuna (`TagFilterButton`).

- **Empaquetado:** El proyecto se ejecuta como script Python local configurado mediante variables de entorno en .env (**`GOOGLE_API_KEY`**, **`GEOAPIFY_API_KEY`**) y dependencias gestionadas en el entorno del proyecto, exportando `mapa_servicios.html` como artefacto visual.

## 4. Criterios de aceptación
[PENDIENTE: se completa en el Bloque 34]

## 5. Plan de construcción por hitos
[PENDIENTE: se completa en el Bloque 34]