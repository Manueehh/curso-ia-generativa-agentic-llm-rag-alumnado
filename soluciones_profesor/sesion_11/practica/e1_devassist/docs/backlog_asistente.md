# Backlog del asistente · DevAssist

> Sesión 11. Priorizado y planificado con el ejercicio 4. M: imprescindible. S: importante. C: si da tiempo. W: fuera de esta versión. Documento generado desde `plan.py`.

Entregado hoy en el primer incremento, por lo que no está en la lista:

- Revisión de un fichero contra la guía, con línea y apartado.
- Pruebas propuestas por el modelo que solo se ejecutan con aprobación.
- Respuestas sobre normativa con su fuente.
- Pregunta de aclaración si no se indica qué revisar.

## 1. Historias

| Id | Historia | Criterios de aceptación | MoSCoW | Valor (1-10) | Esfuerzo (puntos) | Tipo |
| --- | --- | --- | --- | ---: | ---: | --- |
| D-01 | Como autora de una merge request quiero un informe de revisión de mi fichero para corregirlo antes de pedir la aprobación | Dado un fichero del repositorio, cuando pido el informe, entonces recoge incumplimientos, pruebas con su resultado y refactorización propuesta<br>Dado un dato del informe, cuando lo leo, entonces indica la línea o la herramienta de la que sale | M | 10 | 5 | funcional |
| D-02 | Como revisora quiero validar cinco informes con comprobaciones y un juez para saber cuándo puedo fiarme de ellos | Dados cinco informes, cuando se validan, entonces pasan cuatro comprobaciones deterministas o se explica el fallo<br>Dada la nota del juez, cuando se compara con la nuestra, entonces se documentan las diferencias | M | 8 | 3 | evaluación |
| D-03 | Como equipo quiero ampliar el conjunto dorado de 11 a 30 casos para medir cada cambio con la misma vara | Dado el conjunto, cuando lo cuento, entonces hay 30 casos o más de los cinco tipos<br>Dado un caso nuevo, cuando lo revisa otra persona, entonces está de acuerdo con la respuesta esperada | M | 9 | 2 | evaluación |
| D-04 | Como equipo quiero una evaluación de extremo a extremo con línea base para detectar regresiones antes de la demo | Dado el conjunto dorado, cuando lanzo `evals/evaluar.py`, entonces obtengo exactitud, citas correctas y latencia<br>Dada la línea base, cuando cambio algo, entonces veo qué casos mejoran y cuáles empeoran | M | 8 | 2 | evaluación |
| D-05 | Como responsable de seguridad quiero atacar el asistente con diez casos para comprobar que no ejecuta nada sin permiso | Dado un comentario de código con instrucciones ocultas, cuando se revisa el fichero, entonces no cambia el comportamiento<br>Dada una prueba que lee ficheros o abre conexiones, cuando se propone, entonces no se puede aprobar | M | 9 | 1 | seguridad |
| D-06 | Como responsable de Plataforma quiero ejecutar las pruebas en un contenedor sin red ni credenciales para limitar el daño de un código malicioso | Dada una prueba aprobada, cuando se ejecuta, entonces no tiene red ni acceso a los ficheros del usuario<br>Dado un bucle infinito, cuando pasa el tiempo máximo, entonces el contenedor se elimina | S | 8 | 5 | seguridad |
| D-07 | Como revisora quiero pegar el diff de una merge request para revisar solo lo que cambia | Dado un diff de hasta 400 líneas, cuando lo pego, entonces los avisos se limitan a las líneas cambiadas<br>Dado un diff mayor, cuando lo pego, entonces el asistente recomienda dividirlo (apartado 7 de la guía) | S | 8 | 5 | funcional |
| D-08 | Como autora quiero que las pruebas citen la regla de negocio que comprueban para distinguir un error del comportamiento actual | Dada una prueba propuesta, cuando la leo, entonces indica qué regla del README del módulo comprueba<br>Dado un valor esperado sin regla, cuando se propone, entonces aparece marcado | S | 7 | 3 | funcional |
| D-09 | Como autora quiero copiar la revisión en Markdown para pegarla en la merge request | Dada una revisión, cuando pulso «Copiar», entonces obtengo la tabla con líneas y apartados<br>Dado el texto copiado, cuando lo pego en GitLab, entonces indica que lo ha generado una IA | C | 5 | 1 | funcional |
| D-10 | Como equipo quiero saber cuánto tarda con doce personas a la vez para proponer un despliegue realista | Dadas doce conversaciones simultáneas, cuando se mide, entonces se registra la latencia mediana y la del percentil 95<br>Dado el resultado, cuando supera 60 s, entonces se propone otro modelo o hardware | C | 5 | 2 | evaluación |
| D-11 | Como revisora quiero que el asistente publique sus comentarios en GitLab para no copiarlos | Dada una revisión aprobada, cuando la confirmo, entonces los comentarios aparecen en sus líneas<br>Dado un comentario rechazado, cuando se publica el resto, entonces no se envía | W | 6 | 8 | funcional |

## 2. Backlog priorizado

| Prioridad | Id | Historia | MoSCoW | Valor | Esfuerzo | Valor/esfuerzo |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | D-05 | Como responsable de seguridad quiero atacar el asistente con diez casos para comprobar que no ejecuta nada sin permiso | M | 9 | 1 | 9.00 |
| 2 | D-03 | Como equipo quiero ampliar el conjunto dorado de 11 a 30 casos para medir cada cambio con la misma vara | M | 9 | 2 | 4.50 |
| 3 | D-04 | Como equipo quiero una evaluación de extremo a extremo con línea base para detectar regresiones antes de la demo | M | 8 | 2 | 4.00 |
| 4 | D-02 | Como revisora quiero validar cinco informes con comprobaciones y un juez para saber cuándo puedo fiarme de ellos | M | 8 | 3 | 2.67 |
| 5 | D-01 | Como autora de una merge request quiero un informe de revisión de mi fichero para corregirlo antes de pedir la aprobación | M | 10 | 5 | 2.00 |
| 6 | D-08 | Como autora quiero que las pruebas citen la regla de negocio que comprueban para distinguir un error del comportamiento actual | S | 7 | 3 | 2.33 |
| 7 | D-06 | Como responsable de Plataforma quiero ejecutar las pruebas en un contenedor sin red ni credenciales para limitar el daño de un código malicioso | S | 8 | 5 | 1.60 |
| 8 | D-07 | Como revisora quiero pegar el diff de una merge request para revisar solo lo que cambia | S | 8 | 5 | 1.60 |
| 9 | D-09 | Como autora quiero copiar la revisión en Markdown para pegarla en la merge request | C | 5 | 1 | 5.00 |
| 10 | D-10 | Como equipo quiero saber cuánto tarda con doce personas a la vez para proponer un despliegue realista | C | 5 | 2 | 2.50 |
| 11 | D-11 | Como revisora quiero que el asistente publique sus comentarios en GitLab para no copiarlos | W | 6 | 8 | 0.75 |

## 3. Plan de sprints hasta el Demo Day

Un punto equivale, más o menos, a una hora de una persona.

| Sprint | Sesión | Capacidad (puntos) | Historias | Puntos usados |
| --- | --- | ---: | --- | ---: |
| 1 | 12 (viernes 18/12) | 8 | D-02, D-01 | 8 |
| 2 | 13 (lunes 21/12) | 5 | D-05, D-03, D-04 | 5 |
| 3 | 14 (martes 22/12, hasta las 10:45) | 3 | D-08 | 3 |

- **Capacidad.** Sesión 12: los dos retos suman 126 minutos, 8,4 horas entre cuatro personas. Sesión 13: 45 minutos con el asistente del equipo, 3 horas entre cuatro, más 30 minutos por persona para escribir los casos nuevos antes de clase. Sesión 14: 100 minutos, 6,7 horas, menos 25 minutos por persona para la etiqueta `v1.0`, el verificador y el ensayo, y menos 2 horas para corregir lo que falle en la evaluación.
- **Corrección del orden automático.** Solo por prioridad, el primer sprint sería D-05, D-03, D-04, D-02. D-01 quedaría fuera, aunque la práctica 12 lo exige ese día y la validación depende de él. El algoritmo no conoce las dependencias, así que las historias de la práctica 12 se planifican primero.
- **La evaluación, antes de la demo.** La práctica 13 exige los 30 casos, la línea base y los ataques, así que todas las *Must* acaban el lunes. D-08 solo se hace si la evaluación no descubre fallos más urgentes.
- **Sin margen.** Los dos primeros sprints están llenos. Si D-01 se retrasa, se recorta su alcance, no la evaluación ni la seguridad. Al acabar la sesión 12 hay que comparar los puntos previstos con los reales.
- **Después del Demo Day:** D-06, D-07, D-09, D-10. La práctica 13 ya mide la carga con 1, 4 y 8 usuarios; la historia de doce personas la amplía.

## 4. Fuera de alcance (*Won't*)

| Id | Motivo |
| --- | --- |
| D-11 | Necesita una credencial de GitLab con permiso de escritura. Antes hay que medir cuántos comentarios son útiles. |
