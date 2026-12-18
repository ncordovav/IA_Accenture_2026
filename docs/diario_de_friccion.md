# Diario de fricción del caso modelo

Proyecto seguido: asistente-ajeno, con un README de seis líneas.
Cada fila es un momento en que me detuve o tuve que adivinar.

| Nº | Qué pasó | Qué faltaba | Sección |
|----|----------|-------------|---------|
| 1 | La carpeta tiene 47 entradas y ninguna guía de cuál importa. | Qué hay en cada carpeta. | Estructura |
| 2 | El README solo decía "docker compose up". No supe si necesitaba Docker, qué versión de Python ni qué puertos. | Lo que hay que tener antes de empezar. | Requisitos |
| 3 | Con un entorno nuevo, pytest dijo "No module named pytest". | Los pasos de instalación. | Instalación |
| 4 | Instalé pytest a mano y falló por httpx2. Hay dos archivos de requisitos y nada dice cuál. | Qué archivo instalar y para qué. | Instalación |
| 5 | Sin Docker no supe cómo arrancar. Lo encontré leyendo la última línea del Dockerfile. | El comando para arrancar sin contenedor. | Cómo arrancar |
| 6 | "/salud" respondió "sin clave" y no supe si era un error. | Qué debe verse cuando todo va bien. | Cómo comprobar |
| 7 | El archivo ".env.example" estaba oculto y ninguna variable estaba explicada. | Cada variable, si es secreto y su valor por omisión. | Configuración |
| 8 | No supe qué enviar a "/consultas": usé "question" y dio 422. | Las operaciones y el cuerpo de cada una. | Descripción |
| 9 | Las respuestas salían literales del manual y "/salud" decía "simulado". Nada lo explicaba. | Por qué el modelo es simulado. | Decisiones |
| 10 | Con el puerto 8000 ocupado, uvicorn dijo "address already in use". | Qué hacer cuando el puerto está ocupado. | Problemas frecuentes |