# Verificación cruzada del despliegue
Revisor: Ninotschka Córdova
Repositorio revisado: IA_Accenture_2026 (rama main)
Fecha: 2026-12-06
Se siguió únicamente: README.md

## Resultado por criterio
- VC-1 : PASA - (Clon limpio) el clon compila sin archivos locales.
- VC-2 : PASA - (configuración documentada) .env.example lista `GEMINI_API_KEY` y `ENTORNO`, y el README explica cada una.
- VC-3 : PASA - (arranque con un comando) `docker compose up -d --build` levanta los dos servicios.
- VC-4 : PASA - (servicios sanos y alcanzables) api e interfaz en healthy; responden en los puertos 8000 y 8080.
- VC-5 : PASA - (comportamiento verificable) `python verificar_stack.py` cumple 7 de 7.
- VC-6 : PASA - (sin secretos y apagado limpio) `docker compose down` no deja contenedores.

## Hallazgos
- Hallazgo 1 (VC-4): el README no indicaba que la interfaz queda en el puerto 8080.
  Decisión: aceptado - se agregó la dirección http://127.0.0.1:8080 a la sección de arranque.
- Hallazgo 2 (VC-5): El README no indicaba que para ejecutar `python verificar_stack.py` requería instalar dependencias con archivo `requirements.txt` ubicado en la raíz del proyecto.
  Decisión: aceptado - Se actualiza README.

## Hallazgos
- Hallazgo 1 (VC-4): el README no indicaba que la interfaz queda en el puerto 8080.
  Decisión: aceptado - se agregó la dirección http://127.0.0.1:8080 a la sección de arranque.
- Hallazgo 2 (VC-5): El README no indicaba que para ejecutar `python verificar_stack.py` requería instalar dependencias con archivo `requirements.txt` ubicado en la raíz del proyecto.
  Decisión: aceptado - Se actualiza README.
