# Ficha de Diseño Funcional
 
## 1. Problema de negocio
**Quién tiene el problema:** Personas que necesitan realizar trámites o cobros presenciales en oficinas de servicios públicos (como Registro Civil, sucursales de pago ChileAtiende y Fonasa) en la Región Metropolitana. El enfoque principal es en adultos mayores, personas con movilidad reducida y/o quienes se encuentren de paso por Santiago por distintos motivos que requieran optimizar en tiempo, desplazamientos y gastos asociados los trámites a realizar.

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

- RF-06: Interfaz web con login e historial.

- RF-07: Inclusión de otros servicios públicos.

- RF-08: Integración con sistema RED (microbuses).

- RF-09: Soporte multilingüe del modelo.

### Requerimientos no funcionales

- RNF-01: La generación del mapa interactivo debe completarse en menos de 30 segundos en ejecución local estándar.

- RNF-02: El 100% de los servicios debe mostrar en su ventana emergente del mapa interactivo al menos nombre, comuna y dirección junto con la estación de Metro más cercana.

### Alcance

Imprescindible: RF-01, RF-02, RF-03, RF-04, RF-05

Deseable: RF-06

Fuera de alcance: RF-07, RF-08, RF-09


## 3. Arquitectura de la solución:

El diseño general del sistema y el flujo entre componentes se documentan en `docs/diagrama_arquitectura.png`.

![Diagrama de arquitectura](./diagrama_arquitectura.png)


- **Modelo:** Gemini mediante API, con la clave en el archivo `.env`.

- **Vector store:** Chroma persistido en la carpeta `indice/`.

- **Orquestación:** Recuperación, filtro de inyección, generación con citas y elaboración de mapa interactivo.

- **Exposición:** Servicio FastAPI con un endpoint de consulta.

- **Empaquetado:** Imagen Docker con el índice montado como volumen.

## 4. Criterios de aceptación
- CA-01 (RF-01): Al enviar la pregunta "¿Cuál es la dirección del Registro Civil en Ñuñoa?" al endpoint de consulta, la respuesta es un JSON con los campos "respuesta" y "fuentes".
- CA-02 (RF-02): Para esa misma pregunta, "fuentes" contiene la URL del sitio oficial y la respuesta menciona la dirección u horario de atención del servicio.
- CA-03 (RF-02): Ante la pregunta "¿Dónde se ubica la Municipalidad de Maipú?", servicio que el MVP no cubre, la respuesta dice que no encuentra la información y el campo "fuentes" va vacío.
- CA-04 (RF-03, RF-04, RNF-01): Al consultar por el mapa con las ubicaciones del Registro Civil, locales de pago de ChileAtiende y Fonasa, la aplicación lo genera en menos de 30 segundos junto con la ubicación de las estaciones de Metro.
- CA-05 (RNF-02): Tras generar el mapa interactivo, se implementa filtro por comuna y/o nombre de servicio público aplicable al 100% de las direcciones indexadas.
- CA-06 (RF-05): Siguiendo solo el README en un equipo limpio, el servicio responde a CA-01 a los 10 minutos o antes.

## 5. Plan de construcción por hitos

Horas disponibles: 40 h
Margen de imprevistos: 9 h
- H1 (5 h): Servicio FastAPI con el endpoint de consulta. Cubre: RF-01. Se comprueba con: CA-01.
- H2 (7 h): Respuestas con fuente desde el índice persistido. Cubre: RF-02. Se comprueba con: CA-02, CA-03.
- H3 (8 h): Mapa georreferenciado interactivo con ubicaciones de servicios y estaciones de Metro. Cubre: RF-03, RF-04. Se comprueba con: CA-04, CA-05.
- H4 (3 h): Servicio empaquetado en un contenedor. Cubre: RF-05. Se comprueba con: CA-06.
- H5 (8 h): Pruebas, documentación y ensayo de la defensa. Cubre: RNF-01, RNF-02. Se comprueba con: CA-05, CA-06.