# Datos de servicios

El archivo `servicios.csv` contiene un documento por fila. Sus columnas son:

`corpus.csv` es un archivo legado de exportación; el servicio utiliza `servicios.csv`.

- `id_doc`: identificador numérico único. Debe coincidir con `id_doc` en `coordenadas_corpus.csv` si el documento tendrá marcador en el mapa.
- `servicio`: nombre del servicio usado por los filtros y las respuestas.
- `comuna`: comuna del punto de atención.
- `page_content`: texto que se entrega al RAG. Incluye dirección y horario cuando corresponda.
- `fuente`: URL oficial que se muestra como fuente de la respuesta y del mapa.

Para incorporar una atención nueva, agrega una fila y, si debe aparecer en el mapa, agrega también sus coordenadas en `coordenadas_corpus.csv`. Los documentos sin coordenadas siguen disponibles para consultas del RAG, pero no aparecen como marcadores. Al reiniciar el servicio, se detectará el cambio y se actualizará automáticamente el índice Chroma.

## Estaciones de Metro

El archivo `estaciones_metro.csv` contiene una estación por fila con estas columnas:

- `nombre`: nombre de la estación.
- `linea`: línea o combinación de líneas.
- `comuna`: comuna donde está ubicada.
- `lat`: latitud decimal.
- `lon`: longitud decimal.

Al agregar o modificar una estación, el servicio la incorporará al mapa y recalculará la estación más cercana de cada servicio cuando se reinicie.
