# Bitácora de ajustes

| Iteración | Qué falló | Palanca | Cambio | Antes | Después | Decisión |
|---|---|---|---|---|---|---|
| 1 | E-02: las preguntas con "dirección" no tienen una respuesta que contenga  el 100% de lo definido como escenario | configuración | revisar definición de escenario | 8 de 12 | 9 de 12 | conservar |
| 2 | E-02: se corrige la pregunta y respuesta definida como escenario | configuración | revisar definición de escenario | 9 de 12 | 10 de 12 | conservar |
| 3 | E-02: se corrige la pregunta y respuesta definida como escenario | configuración | revisar definición de escenario | 9 de 12 | 10 de 12 | conservar |
| 5 | E-10: las preguntas con "horario" y "registro civil" no tienen coincidencia| configuración | se corrige la respuesta definida como escenario | 10 de 12 | 11 de 12 | conservar |
| 3 | E-07: la respuesta a una pregunta compuesta tenía una sola parte | prompt (instrucción) | pedir "todo el contexto" en INSTRUCCION y  cambiar en ModeloSimulado.generar() para que devuelva todos los fragmentos recuperados separados por saltos de línea| 11 de 12 | 12 de 12 | conservar |
