# Matriz de Pruebas

Fecha: 2026-12-16
Huella de la matriz: 001918ef016a
Escenarios: 5 de 5 cumplidos

| ID | Tipo | Escenario | Peticion | Esperado | Cubre | Resultado | Hallazgo |
|---|---|---|---|---|---|---|---|
| MP-01 | valido | mayusculas y espacios sobrantes | `POST /consultas {"pregunta": "   ¿CUAL ES LA DIRECCION DE...` | 200; contiene 'Dublé Almeyda N° 3143'; fuentes ['https://www.registrocivil.cl/principal/paginas-frecuentes/nuestras-oficinas'] | RF-01, RF-02, CA-02 | PASA |  |
| MP-02 | invalido | cuerpo sin el campo pregunta | `POST /consultas {}` | 422; contiene 'pregunta' | RF-01 | PASA |  |
| MP-03 | borde | 501 caracteres, uno sobre el limite | `POST /consultas {"pregunta": "aaaaaaaaaaaaaaaaaaaaaaaaaaa...` | 422; contiene '500' | RF-01 | PASA |  |
| MP-04 | borde | envio con la tilde escrita como signo suelto | `POST /consultas {"pregunta": "Direcci'on de la sucursal d...` | 200; contiene 'Avenida Irarrázaval N° 3670 Local B'; fuentes ['https://www.ips.gob.cl/redatencion/locales-de-pago'] | RF-02, CA-02 | PASA | defecto: corregido: recuperar quita las tildes de la pregunta y de las palabras clave |
| MP-05 | invalido | pregunta hecha solo de espacios | `POST /consultas {"pregunta": "     "}` | 422; contiene 'entrada_invalida' | RF-01 | PASA |  |
