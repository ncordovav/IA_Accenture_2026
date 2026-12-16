# Registro de ejecución

<!-- AUTO:INICIO -->
## Ejecución

| Campo | Valor |
|---|---|
| Fecha (UTC) | 2026-12-16 02:11:45 |
| Commit del código | 040571b (con cambios sin confirmar) |
| Python | 3.13.12 |
| Imágenes | asistente-soporte/api:0.4 (healthy), asistente-soporte/interfaz:0.1 (healthy) |

## Componentes

| Componente | Modo | Detalle |
|---|---|---|
| Interfaz web | real | contenedor asistente-soporte/interfaz |
| API | real | contenedor asistente-soporte/api |
| Recuperación | simulado | manual en memoria (cadena.py) |
| Modelo | respaldo | ModeloRespaldo, porque el modelo real no esta listo |

## Resultados

- Escenarios: 12 de 12 cumplidos (por la interfaz).
- Pruebas automáticas: 62 pasan, 4 fallan.
- Ajustes: 5 iteraciones, 5 conservadas (ver docs/bitacora_ajustes.md).

| Escenario | Categoría | Resultado |
|---|---|---|
| E-01 | frecuente | pasa |
| E-02 | frecuente | pasa |
| E-03 | variante | pasa |
| E-04 | variante | pasa |
| E-05 | variante | pasa |
| E-06 | variante | pasa |
| E-07 | compuesta | pasa |
| E-08 | fuera de alcance | pasa |
| E-09 | fuera de alcance | pasa |
| E-10 | control | pasa |
| E-11 | error esperado | pasa |
| E-12 | error esperado | pasa |
<!-- AUTO:FIN -->

## Qué se observó

Las 12 respuestas llegaron por la interfaz y la API en el primer intento.

## Qué no se probó

El modelo real: todas las respuestas salen de ModeloRespaldo. porque el modelo real no esta listo.

## Siguiente paso

Validar que se obtienen las respuestas correctas para el servicio "ChileAtiende" cuando se consulta usando "Chile Atiende", "IPS", "Caja Los Héroes" (sucursal de pago de beneficios.)
