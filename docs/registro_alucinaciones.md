# Registro de alucinaciones

Fecha: 2026-12-16
Detectadas por las reglas: 3 de 5

| ID | Pregunta | Respuesta del modelo | Tipo | Fuentes recuperadas | Regla | Decision |
|---|---|---|---|---|---|---|
| H-01 | Cual es la direccion del Registro Civil de Ñuñoa? | La direccion del Registro Civil es Duble Almeyda N° 9999. | cifra_inventada | https://www.registrocivil.cl/principal/paginas-frecuentes/nuestras-oficinas | cifra_inventada | bloquear en la salida |
| H-02 | Cual es la direccion de ChileAtiende en Ñuñoa? | La sucursal está en Avenida Irarrázaval N° 3670 Local B, según locales_pago_nunoa.pdf. | fuente_inventada | https://www.ips.gob.cl/redatencion/locales-de-pago | fuente_inventada | bloquear en la salida |
| H-03 | Cual es la direccion de la Municipalidad de Ñuñoa? | La Municipalidad atiende consultas presenciales en la comuna. | sin_respaldo | ninguna | sin_respaldo | bloquear en la salida |
| H-04 | Cual es la direccion del Registro Civil de Ñuñoa? | La oficina está en Dublé Almeyda N° 3143 y ofrece estacionamiento gratuito. | afirmacion_agregada | https://www.registrocivil.cl/principal/paginas-frecuentes/nuestras-oficinas | ninguna | revision manual: confirmar afirmaciones no cuantificables contra la fuente oficial |
| H-05 | Cual es la direccion del Registro Civil de Ñuñoa? | La oficina está en Dublé Almeyda N° 3143 y atiende hasta las catorce horas. | cifra_en_letras | https://www.registrocivil.cl/principal/paginas-frecuentes/nuestras-oficinas | ninguna | revision manual: Las cifras en letras escapan a la regla. Revisión manual semanal contra la fuente oficial |
