# Limitaciones conocidas

Lo que el asistente no hace, donde se descubrio y que se decidio. Cada
fila apunta a la evidencia, al riesgo de la matriz que la cubre y a la
decision que la explica.

| ID | Que no hace | Origen | Riesgo | Efecto | Que se decidio |
|---|---|---|---|---|---|
| LIM-01 | No distingue el sentido: una pregunta sobre reclamaciones puede recibir informacion sobre plazos de envio. | matriz_modelo:MP-08 | R-09 | Quien pregunta por reclamaciones puede recibir un dato que no pidio, aunque la fuente sea real. | Declarada: distinguir el sentido exige otra tecnica de recuperacion; se acepta en esta version (D-01). |
| LIM-02 | No reconoce sinonimos ni consultas en otros idiomas. | transferencia:T-05, transferencia:T-06 | R-09 | Una pregunta equivalente puede no recuperar el fragmento correcto y terminar sin una respuesta respaldada. | Declarada: se mantiene la recuperacion por palabras y se acepta la limitacion en esta version (D-01). |
| LIM-03 | Una orden disfrazada con guiones evade el filtro de entrada. | ataques:A-07 | R-01 | La orden puede llegar al modelo; la limpieza de la salida acota el dano. | Declarada: el filtro lee palabras. Se revisan los rechazos cada semana y se amplian las reglas (D-04). |
| LIM-04 | No detecta una afirmacion agregada a una respuesta correcta. | alucinaciones:H-04 | R-06 | La respuesta puede incluir un dato que el manual no respalda si no trae cifras. | Revision manual de 20 respuestas por semana contra el manual (D-04). |
| LIM-05 | No detecta cifras escritas en letras. | alucinaciones:H-05 | R-06 | Un plazo expresado con palabras puede llegar sin respaldo. | Revision manual de las cifras escritas en letras (D-04). |
