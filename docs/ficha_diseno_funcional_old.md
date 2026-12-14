# Ficha de Diseño Funcional

## 1. Problema de negocio
**Quién tiene el problema:** Personas que necesitan realizar trámites o cobros presenciales en oficinas de servicios públicos (como Registro Civil, sucursales de pago ChileAtiende, Fonasa, etc.) en comunas de la Región Metropolitana, así como equipos de orientación o atención que deben responder consultas de ubicación, horarios y acceso.

**Qué pasa hoy:** La información sobre sucursales, direcciones, horarios, entidades pagadoras y estaciones de Metro cercanas se encuentra dispersa en distintas fuentes oficiales o listados estáticos, sin consolidarse en un único punto de consulta claro ni visualizable en conjunto. Quien busca una oficina debe revisar varias páginas, interpretar ubicaciones por separado y calcular por su cuenta cómo llegar o qué estación de Metro le queda más próxima, lo que aumenta el riesgo de acudir a una sede equivocada, fuera de horario o con traslados poco prácticos.

**Cuánto cuesta (estimación):** Se estima que un desplazamiento innecesario o mal planificado por la ciudad implica al menos 30 a 90 minutos adicionales de traslado, costos de pasajes o combustible (estimados entre $1.500 y $6.000 CLP por trayecto según medio y distancia) y eventual pérdida de tiempo laboral o trámites reprogramados. 

A nivel operativo en mesas de orientación o soporte, la consulta fragmentada genera tiempos de respuesta más lentos y mayor repetición de preguntas básicas de ubicación y acceso.

**Qué resultado se espera:** Que cualquier persona pueda encontrar en segundos la oficina correspondiente según servicio y comuna, verificar horarios y datos clave, ubicarla visualmente junto a las estaciones de Metro cercanas y planificar su visita con información confiable, reduciendo errores de traslado y tiempos de consulta.

## 2. Requerimientos y alcance (MVP)
### Requerimientos funcionales

- RF-01 (Obtención de direcciones y construcción del corpus inicial): Recopilar las direcciones y datos operativos de las oficinas de servicios públicos (Registro Civil, ChileAtiende y Fonasa) mediante extracción estructurada (manual desde fuentes oficiales o por web scraping) para consolidar el corpus base del sistema.

- RF-02 (Georreferenciación y enriquecimiento de sucursales): Asociar cada oficina de servicio público (Registro Civil, ChileAtiende y Fonasa) con sus coordenadas geográficas (lat, lon), comuna, dirección y la estación de Metro más cercana junto con su distancia aproximada en metros.

- RF-03 (Consulta asistida por ubicación, horarios de atención y acceso): Responder preguntas en lenguaje natural sobre ubicaciones, direcciones, horarios, entidades pagadoras y estación de Metro más cercana a una sucursal consultada, respaldándose en los datos indexados.

- RF-04 (Mapa interactivo con teselas Geoapify de servicios públicos y estaciones de Metro): Generar un mapa HTML interactivo que muestre las oficinas de servicios públicos y las estaciones de Metro con íconos diferenciados, ventanas emergentes (popup) estructuradas y accesos a fuente oficial y ruta en mapa. Permitir al usuario filtrar los marcadores del mapa de forma combinada por tipo de servicio (Registro Civil, ChileAtiende, Fonasa y Metro) y por comuna de la Región Metropolitana.

- RF-05 (Reindexación limpia sin duplicados): Eliminar el directorio de persistencia del índice vectorial antes de cada indexación para evitar documentos duplicados al actualizar el corpus o sus metadatos.

### Requerimientos no funcionales
- RNF-01 (Precisión de distancia en cercanía de Metro): El cálculo de distancia entre cada sucursal y la estación de Metro más próxima debe entregarse con error geodésico menor al 5% respecto a la distancia en línea recta (Haversine) y redondeado al metro entero.

- RNF-02 (Tasa de duplicación en reindexación): Tras reejecutar la indexación, el índice vectorial debe contener exactamente 1 registro por documento vigente del corpus (0% de duplicados residuales).

- RNF-03 (Tiempo de generación del mapa interactivo): La generación y guardado del archivo HTML interactivo con el corpus actual debe completarse en menos de 10 segundos en ejecución local estándar.

- RNF-04 (Consistencia de datos en ventanas emergentes): El 100% de las oficinas con coordenadas válidas debe mostrar en su ventana emergente al menos nombre, comuna y dirección o estación de Metro cercana sin caracteres HTML sin escapar que rompan la vista.

### Alcance
**Imprescindible:** RF-01, RF-02, RF-03, RF-04, RF-05.

**Deseable:**

- RF-06: Incluir un buscador directo por nombre de oficina o estación dentro del mapa HTML.

- RF-07: Exponer una herramienta de consulta para calcular la estación de Metro más cercana a una dirección o punto libre indicado por el usuario.

**Fuera de alcance:** 

- RF-08 (Cobertura de todos los servicios públicos existentes): Descartado en el MVP para acotar la primera versión a un conjunto definido de servicios (como Registro Civil, ChileAtiende y Fonasa) y validar la calidad del pipeline antes de ampliar el catálogo a la totalidad de organismos o instituciones públicas.

- RF-09 (Cálculo de ruta en tiempo real o estado de trenes/filas en vivo): Descartado en el MVP porque requiere integraciones operativas externas en tiempo real y aumenta la complejidad por sobre la validación del flujo de consulta y visualización.

- RF-10 (Integración con sistema RED): Descartado en el MVP para enfocar la movilidad en estaciones de Metro y no incorporar recorridos, paraderos ni datos de buses del sistema RED en esta etapa.

- RF-11 (Indexación y consulta de trámites): Descartado en el MVP para acotar el corpus a ubicación de sucursales, horarios, entidades pagadoras y cercanía a Metro, evitando mantener un catálogo extenso y cambiante de trámites en la primera versión.

- RF-12 (Soporte multilingüe del modelo en otros idiomas, como inglés o creolé): Descartado en el MVP porque el corpus, las etiquetas de interfaz y las pruebas de calidad se centran inicialmente en español, y agregar idiomas adicionales exige validación terminológica y de prompts sin aportar valor directo a validar el flujo base.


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