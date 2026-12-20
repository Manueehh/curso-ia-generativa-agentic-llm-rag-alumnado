# Speech · Práctica 9 · PMO Copilot (máximo 8 minutos)

Presentación: `docs/presentacion_practica_09.pptx`. El mismo texto está en las notas del orador de cada
diapositiva. Unas 750 palabras: a ritmo de exposición (unas 130 por minuto) salen unos 6 minutos, lo que deja
margen para los cambios de ponente y alguna pausa sin pasar de 8 minutos.

| Tramo | Ponente | Diapositivas |
| --- | --- | --- |
| 0:00–1:50 | Raúl | 1 · Portada, 2 · El backlog es ahora un servicio que puede fallar |
| 1:50–3:50 | Adrián | 3 · Seis herramientas, 4 · Ficha de contrato |
| 3:50–6:00 | Jorge | 5 · Robustez, 6 · Pruebas |
| 6:00–8:00 | Manuel | 7 · Ocho ejecuciones, 8 · Lo que aprendimos |

---

## Raúl (0:00–1:50)

**Diapositiva 1 · Portada**

Buenos días. Somos el equipo 3 y trabajamos en PMO Copilot, el asistente que ayuda a la oficina de proyectos de
Atlántica a consultar el backlog y las actas de Faro 2.0. En la práctica 9 le hemos dado herramientas de verdad: con
contrato, con pruebas y preparadas para que el servicio falle. Yo cuento el punto de partida; Adrián, las herramientas y
su contrato; Jorge, la robustez y las pruebas; y Manuel, los resultados.

**Diapositiva 2 · El backlog es ahora un servicio que puede fallar**

En la sesión 8 el agente escribía directamente en un fichero JSON. Pero en Atlántica el backlog vive en una herramienta
de seguimiento: un servicio que puede tardar, caerse o devolver errores. Por eso ahora el agente habla con la API del
backlog que simula el curso, y la arrancamos con un treinta por ciento de fallos para que los problemas aparezcan de
verdad.

Cada llamada recorre cuatro piezas. El modelo propone la herramienta. El registro valida los argumentos con Pydantic
antes de ejecutar nada. La política decide si hace falta permiso. Y el cliente de la API se encarga del tiempo de espera
y de los reintentos. El modelo nunca toca el servicio directamente.

*(Pasa la palabra a Adrián.)*

## Adrián (1:50–3:50)

**Diapositiva 3 · Seis herramientas: cuatro leen y dos cambian datos**

Hemos añadido seis herramientas del backlog. Cuatro son de lectura: listar las historias, consultar una historia
concreta, las métricas de un sprint y las historias que no cumplen la definición de preparado. Dos tienen efectos:
actualizar el estado de una historia y crear una nueva. Esas dos van marcadas con efectos, y la política exige
confirmación humana: si la persona no confirma, no se ejecutan.

Consultar historia no estaba en el plan: salió de una traza en la que el modelo se inventaba un argumento para buscar
una sola historia.

**Diapositiva 4 · Cada herramienta tiene su ficha de contrato**

Cada herramienta tiene su ficha en el contrato: once en total, contando las de sesiones anteriores. La ficha dice qué ve
el modelo, los argumentos con sus restricciones, la salida, los efectos y el permiso, los errores con el mensaje exacto,
si es idempotente y el tiempo de espera.

Por ejemplo, actualizar estado solo acepta los cuatro estados del backlog y un identificador con formato FARO guion
número: cualquier otra cosa se rechaza antes de llegar a la API. Y como es idempotente, reintentarla es seguro.

*(Pasa la palabra a Jorge.)*

## Jorge (3:50–6:00)

**Diapositiva 5 · Los fallos de la API nunca llegan al modelo**

Ahora, qué pasa cuando el servicio falla. Si la API devuelve un error temporal, un 503 o un corte de red, el cliente
reintenta hasta tres veces, esperando medio segundo, uno y dos. Los errores definitivos, como una historia que no
existe, no se reintentan: vuelven al modelo con un mensaje útil. En todas nuestras ejecuciones, ningún 503 llegó al
modelo.

Y si la API está caída del todo, tras cuatro peticiones el agente responde «el sistema de seguimiento no está
disponible» y no inventa ningún dato. Lo mismo con la búsqueda: si cae el servidor de embeddings, pasa a búsqueda léxica
y lo avisa.

**Diapositiva 6 · 35 pruebas: 30 deterministas y 5 con el modelo real**

Todo esto está probado. Tenemos treinta y cinco pruebas de herramientas: treinta deterministas y cinco con el modelo
real. Las deterministas cubren cada herramienta con su caso normal y su frontera, la validación de argumentos, el bucle
con un modelo falso —incluida la recuperación tras un error— y el rechazo de una acción con efectos. Las cinco con qwen3
de 8B pasaron quince de quince en tres pasadas seguidas. Y la suite completa del proyecto da ochenta y nueve pruebas en
verde.

*(Pasa la palabra a Manuel.)*

## Manuel (6:00–8:00)

**Diapositiva 7 · De 3 de 5 a 5 de 5 en ocho ejecuciones**

Medimos con cinco casos del conjunto dorado y repetimos ocho ejecuciones guardando las trazas. La primera dio tres de
cinco: por ejemplo, para los puntos del sprint 22 el agente solo miraba el backlog e ignoraba el acta de cierre. En la
quinta, cuatro de cinco y uno parcial: rebajaba la norma de dos criterios a uno y daba «30 puntos» sin el total.

Tras cada cambio volvimos a ejecutarlo todo, y así descubrimos un fallo nuevo: dejaba sin citar el acta de un riesgo. Lo
corregimos también. La ejecución final da cinco de cinco, y con la API caída la respuesta sigue siendo honesta.

**Diapositiva 8 · Lo que aprendimos**

La lección es una: con un modelo de 8B, pedirle en el prompt que cruce fuentes o que copie una cifra no basta. Lo que se
puede hacer en código no se deja al modelo: por eso la herramienta ya devuelve «3 de 18» y «30 de 34» redactados. Y lo
que queda en manos del modelo se comprueba en código: si rebaja la norma o inventa una causa, la verificación lo marca.

Queda una cosa pendiente: el conjunto dorado de E3-06 solo cita tres historias y, según la metodología, incumplen siete;
proponemos actualizarlo. Gracias.

---

## Preguntas previsibles

| Pregunta | Respuesta (con dato) | Quién |
| --- | --- | --- |
| ¿Por qué no basta con mejorar el prompt? | Lo probamos: en las ejecuciones 1 y 2 la regla del prompt no hizo que cruzara las fuentes; devolverlas en la misma herramienta sí (ejecución 3) | Manuel |
| ¿Cómo sabéis que los reintentos funcionan con el modelo real? | Están en las trazas: por ejemplo, E3-07 en la ejecución 4 hizo 3 peticiones con 2 reintentos y el modelo no vio ningún 503 | Jorge |
| ¿Por qué `crear_historia` no pasa por la API? | La API simulada no tiene `POST`; escribe en el mismo fichero que sirve la API, así que la historia aparece en las consultas | Adrián |
| ¿Qué pasa si la persona confirma un cambio? | Pasa por la API con `PATCH`; lo cubre `test_accion_con_efectos_confirmada_pasa_por_la_api`. Un solo intento con efectos por tarea | Adrián |
| ¿Cómo detectáis duplicados? | Comparamos los términos de los títulos, con sinónimos (login → iniciar sesión): FARO-120, 145 y 146, que el acta del 24/11 confirma | Manuel |
