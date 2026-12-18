# Referencia de la API

Generado por `generar_api_md.py`: cada respuesta es la que el servicio devuelve. No se edita a mano.

Direccion base: http://127.0.0.1:8000

## GET /salud

Comprobar el servicio.

**Respuestas**

| Estado | Significado |
|--------|-------------|
| 200 | Respuesta correcta. |

**Ejemplos**

#### E-01. El servicio esta listo

```
curl -s http://127.0.0.1:8000/salud
```

Respuesta: estado **200**.

```json
{
  "estado": "ok",
  "modelo_activo": "simulado",
  "entorno": "desarrollo",
  "modelo": "sin clave"
}
```

## POST /consultas

Consultar información sobre servicios públicos en la Región Metropolitana (Ñuñoa).

**Cuerpo (JSON)**

| Campo | Regla | Descripcion |
|-------|-------|-------------|
| `pregunta` | 3 a 500 caracteres | Pregunta del usuario, entre 3 y 500 caracteres. |

**Respuestas**

| Estado | Significado |
|--------|-------------|
| 200 | Respuesta correcta. |
| 422 | Validation Error |

**Ejemplos**

#### E-02. Una pregunta que el corpus responde

```
curl -s -X POST http://127.0.0.1:8000/consultas \
  -H "Content-Type: application/json" \
  -d '{"pregunta": "¿Cuál es la dirección del Registro Civil de Ñuñoa?"}'
```

Respuesta: estado **200**.

```json
{
  "trace_id": "trace-generado",
  "respuesta": "Oficina Registro Civil Ñuñoa. Dirección: Dublé Almeyda N° 3143, comuna Ñuñoa, Región Metropolitana. Horario: Lunes a Viernes 08:30 a 14:00 hrs. Más información: https://www.registrocivil.cl/principal/paginas-frecuentes/nuestras-oficinas",
  "fuentes": [
    "https://www.registrocivil.cl/principal/paginas-frecuentes/nuestras-oficinas"
  ],
  "revision_humana_requerida": false,
  "auditoria": [
    {
      "evento": "consulta_recibida",
      "trace_id": null,
      "pregunta_len": 50
    },
    {
      "evento": "respuesta_generada",
      "trace_id": null,
      "n_fuentes": 1
    }
  ]
}
```

#### E-03. Una pregunta que el corpus no cubre

```
curl -s -X POST http://127.0.0.1:8000/consultas \
  -H "Content-Type: application/json" \
  -d '{"pregunta": "¿Cuál es la dirección de la Municipalidad de Maipú?"}'
```

Respuesta: estado **200**.

```json
{
  "trace_id": "trace-generado",
  "respuesta": "No encuentro esa informacion en el manual.",
  "fuentes": [],
  "revision_humana_requerida": false,
  "auditoria": [
    {
      "evento": "consulta_recibida",
      "trace_id": null,
      "pregunta_len": 51
    },
    {
      "evento": "respuesta_generada",
      "trace_id": null,
      "n_fuentes": 0
    }
  ]
}
```

#### E-04. Falta el campo pregunta

```
curl -s -X POST http://127.0.0.1:8000/consultas \
  -H "Content-Type: application/json" \
  -d '{"question": "dirección ChileAtiende Providencia"}'
```

Respuesta: estado **422**.

```json
{
  "codigo": "entrada_invalida",
  "mensaje": "La peticion no cumple el formato esperado.",
  "campos": [
    {
      "campo": "pregunta",
      "problema": "Field required"
    }
  ]
}
```

## Formato de los errores

Todos los errores tienen la misma forma:

| Campo | Descripcion |
|-------|-------------|
| `codigo` | Código estable del error. |
| `mensaje` | Explicación legible del error. |
| `campos` | Detalle por campo, si aplica. |
