# Plan de pruebas parciales

| Componente | Entrada | Salida | Doble | Archivo | Defecto introducido | Detectado |
|---|---|---|---|---|---|---|
| `recuperar` | `pregunta (str), k (int)` | lista de {fuente, texto} | ninguno | tests/parciales/test_recuperar.py | `return resultados[:k] -> return []` al final de recuperar (`servicio/cadena.py`)| sí |
| `construir_prompt` | pregunta (`str`), fragmentos (list[Fragmento]) | texto del prompt (`str`) | fragmentos escritos a mano | tests/parciales/test_prompt.py | `'{contexto}' -> ' '` en `servicio/cadena.py` (pierde el contexto) | sí |
| `generar (modelo)` | texto del prompt | texto de la respuesta | modelo simulado | tests/parciales/test_modelo.py | `return lineas[0] if lineas else SIN_INFORMACION -> return {"respuesta": lineas[0]} if lineas else SIN_INFORMACION` | sí |
| `empaquetar` | texto y fragmentos | pareja (texto, fuentes sin repetir) | fragmentos escritos a mano | tests/parciales/test_empaquetar.py | `if fuente not in fuentes: -> if True:` (repite las fuentes) | sí |
| `configuración` | variables de entorno | entorno, clave, estado del modelo | `monkeypatch` con valores falsos | tests/parciales/test_config.py | `if not clave: -> if False:` (pedir la clave sin ella ya no falla) | sí |
