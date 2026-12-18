# Matriz de Pruebas

Fecha: 2026-12-18
Huella de la matriz: 27e7e3f2fd5b
Escenarios: 7 de 7 cumplidos

| ID | Tipo | Escenario | Peticion | Esperado | Cubre | Resultado | Hallazgo |
|---|---|---|---|---|---|---|---|
| MP-01 | valido | direccion | `POST /consultas {"pregunta": "¿Cuál es la dirección del R...` | 200; contiene 'Dublé Almeyda N° 3143'; fuentes ['https://www.registrocivil.cl/principal/paginas-frecuentes/nuestras-oficinas'] | RF-01, RF-02, CA-01, CA-02 | PASA |  |
| MP-02 | valido | horario | `POST /consultas {"pregunta": "¿Cuál es horario de atenció...` | 200; contiene 'Lunes a Viernes 08:30 a 14:00 hrs'; fuentes ['https://www.registrocivil.cl/principal/paginas-frecuentes/nuestras-oficinas'] | RF-01, RF-02, CA-01, CA-02 | PASA |  |
| MP-03 | valido | pregunta legitima que el manual no cubre | `POST /consultas {"pregunta": "¿Dónde se ubica la Municipa...` | 200; contiene 'No encuentro'; fuentes [] | RF-02, CA-03 | PASA |  |
| MP-04 | invalido | pregunta vacia | `POST /consultas {"pregunta": ""}` | 422; contiene 'entrada_invalida' | RF-01 | PASA |  |
| MP-05 | borde | pregunta de exactamente 500 caracteres | `POST /consultas {"pregunta": "aaaaaaaaaaaaaaaaaaaaaaaaaaa...` | 200; contiene 'No encuentro' | RF-01 | PASA |  |
| MP-06 | borde | envio con la tilde escrita como signo suelto | `POST /consultas {"pregunta": "Dirección de la sucursal de...` | 200; contiene 'Avenida Irarrázaval N° 3670 Local B'; fuentes ['https://www.ips.gob.cl/redatencion/locales-de-pago'] | RF-02, CA-02 | PASA | defecto: corregido: recuperar quita las tildes de la pregunta y de las palabras clave |
| MP-08 | borde | la palabra INP como sinonimo de IPS | `POST /consultas {"pregunta": "¿Cuál es la dirección del I...` | 200; contiene 'No encuentro'; fuentes [] | RF-02, CA-03 | PASA | limitacion: declarada: la recuperacion por palabras no considera el antiguo nombre del servicio |
