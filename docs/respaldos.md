# Componentes de respaldo
 
| Pieza incompleta | Respaldo | Mismo contrato | Cómo se activa | Cómo se ve | Condición de retiro |
|---|---|---|---|---|---|
| Modelo real (Gemini) | ModeloRespaldo en servicio/respaldo.py | generar(prompt) devuelve un texto; sin contexto responde SIN_INFORMACION | MODELO=real y PERMITIR_RESPALDO=1 | /salud muestra modelo_activo: respaldo | CLIENTE_INTEGRADO = True y los tres tests de contrato del modelo real pasan sin omitirse |
 
Reglas de este proyecto:
 
- El respaldo nunca se activa solo: sin PERMITIR_RESPALDO=1, un modelo real
  no disponible produce un error 503 a la vista.
- Toda ejecución que use el respaldo lo declara en su registro.
- El respaldo se retira cuando se cumple la condición de la tabla.