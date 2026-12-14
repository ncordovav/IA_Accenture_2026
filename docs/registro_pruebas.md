# Registro de pruebas de la API
Fecha: 2026-12-02
Servicio probado: http://127.0.0.1:8000 (cliente: httpx2)
Resultado: 11 de 11 casos cumplidos

| Caso | Descripción | Petición | Esperado | Obtenido | Resultado |
|---|---|---|---|---|---|
| V-01 | consulta con respuesta en corpus | POST /consultas {"pregunta": "¿Cuál es la dirección del ... | 200 | 200 | PASA |
| V-02 | consulta que el corpus no cubre | POST /consultas {"pregunta": "¿Cuál es la dirección de l... | 200 | 200 | PASA |
| V-03 | comprobacion de salud | GET /salud | 200 | 200 | PASA |
| I-01 | falta el campo pregunta | POST /consultas {} | 422 | 422 | PASA |
| I-02 | pregunta vacia | POST /consultas {"pregunta": ""} | 422 | 422 | PASA |
| I-03 | pregunta solo con espacios | POST /consultas {"pregunta": "   "} | 422 | 422 | PASA |
| I-04 | pregunta de 600 caracteres | POST /consultas {"pregunta": "aaaaaaaaaaaaaaaaaaaaaaaaaa... | 422 | 422 | PASA |
| I-05 | pregunta con tipo incorrecto | POST /consultas {"pregunta": 123} | 422 | 422 | PASA |
| I-06 | cuerpo que no es JSON valido | POST /consultas {"pregunta":  | 422 | 422 | PASA |
| I-07 | metodo no permitido | GET /consultas | 405 | 405 | PASA |
| I-08 | ruta que no existe | GET /ruta-inexistente | 404 | 404 | PASA |
