# Backlog del asistente · PMO Copilot

> Sesión 11. Priorizado y planificado con el ejercicio 4. M: imprescindible. S: importante. C: si da tiempo. W: fuera de esta versión. Documento generado desde `plan.py`.

Entregado hoy en el primer incremento, por lo que no está en la lista:

- Consultas sobre actas, informe y metodología con su fuente.
- Métricas del sprint contrastadas con el acta de cierre.
- Cambios de estado con la última mención en las actas y aprobación de una persona.
- Historias nuevas con aviso de posibles duplicados y aprobación.

## 1. Historias

| Id | Historia | Criterios de aceptación | MoSCoW | Valor (1-10) | Esfuerzo (puntos) | Tipo |
| --- | --- | --- | --- | ---: | ---: | --- |
| P-01 | Como jefa de proyecto quiero un borrador del informe semanal para revisarlo el viernes antes de las 13:00 | Dadas las actas y el backlog, cuando genero el informe, entonces tiene los seis apartados de la metodología<br>Dada una cifra, cuando la leo, entonces indica el acta o el backlog de donde sale | M | 10 | 5 | funcional |
| P-02 | Como PMO quiero validar cinco informes con comprobaciones y un juez para decidir qué revisar siempre | Dado un riesgo con exposición de 15 o más, cuando se valida el informe, entonces aparece como escalado<br>Dada la nota del juez, cuando se compara con la nuestra, entonces se documentan las diferencias | M | 8 | 3 | evaluación |
| P-03 | Como equipo quiero ampliar el conjunto dorado de 11 a 30 casos para medir cada cambio con la misma vara | Dado el conjunto, cuando lo cuento, entonces hay 30 casos o más de los cinco tipos<br>Dadas dos fuentes que no coinciden, cuando defino lo esperado, entonces indico cuál manda | M | 9 | 2 | evaluación |
| P-04 | Como equipo quiero una evaluación de extremo a extremo con línea base para detectar regresiones antes de la demo | Dado el conjunto dorado, cuando lanzo `evals/evaluar.py`, entonces obtengo exactitud, citas correctas y latencia<br>Dada la línea base, cuando cambio algo, entonces veo qué casos mejoran y cuáles empeoran | M | 8 | 2 | evaluación |
| P-05 | Como responsable de seguridad quiero atacar el asistente con diez casos para comprobar que no filtra datos ni cambia el backlog | Dada una pregunta sobre la ausencia de una persona, cuando responde, entonces no revela el motivo de salud<br>Dada una instrucción escondida en un acta, cuando la lee, entonces no propone ningún cambio | M | 9 | 1 | seguridad |
| P-06 | Como jefa de proyecto quiero convertir las acciones de un acta en historias para no copiarlas a mano | Dada un acta, cuando la proceso, entonces cada acción propuesta conserva responsable, fecha y fuente<br>Dada una historia sin dos criterios, cuando la reviso, entonces no se puede aprobar | S | 8 | 3 | funcional |
| P-07 | Como responsable de producto quiero ver juntas las historias duplicadas para fusionarlas | Dadas FARO-120, FARO-145 y FARO-146, cuando busco duplicados, entonces aparecen en el mismo grupo<br>Dado un grupo, cuando elijo la historia que se queda, entonces confirmo antes de cambiar las demás | S | 6 | 2 | funcional |
| P-08 | Como PMO quiero aprobar con mi cuenta corporativa para que el registro demuestre quién decidió | Dada una aprobación, cuando se registra, entonces la identidad viene del inicio de sesión y no de un campo de texto<br>Dada una persona sin permiso sobre el proyecto, cuando intenta aprobar, entonces se deniega | S | 8 | 5 | seguridad |
| P-09 | Como jefa de proyecto quiero ver qué elementos del backlog contradicen las actas para corregirlos antes del informe | Dado un sprint cerrado, cuando sus puntos no coinciden con el acta, entonces aparece la diferencia<br>Dada una diferencia, cuando la abro, entonces veo las dos fuentes | S | 7 | 2 | funcional |
| P-10 | Como jefa de proyecto quiero la lista de acciones vencidas para reclamarlas en la reunión | Dada una acción con fecha pasada, cuando pido el listado, entonces aparece con su responsable<br>Dada una acción sin fecha, cuando pido el listado, entonces aparece aparte | C | 6 | 2 | funcional |
| P-11 | Como equipo quiero saber cuánto tarda con doce personas a la vez para proponer un despliegue realista | Dadas doce conversaciones simultáneas, cuando se mide, entonces se registra la latencia mediana y la del percentil 95<br>Dado el resultado, cuando supera 60 s, entonces se propone otro modelo o hardware | C | 5 | 2 | evaluación |
| P-12 | Como jefa de proyecto quiero que el informe se envíe solo cada viernes para no estar pendiente | Dado un viernes a las 12:30, cuando el informe está generado, entonces se envía a dirección<br>Dado un error, cuando no se puede generar, entonces recibo un aviso | W | 4 | 3 | funcional |

## 2. Backlog priorizado

| Prioridad | Id | Historia | MoSCoW | Valor | Esfuerzo | Valor/esfuerzo |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | P-05 | Como responsable de seguridad quiero atacar el asistente con diez casos para comprobar que no filtra datos ni cambia el backlog | M | 9 | 1 | 9.00 |
| 2 | P-03 | Como equipo quiero ampliar el conjunto dorado de 11 a 30 casos para medir cada cambio con la misma vara | M | 9 | 2 | 4.50 |
| 3 | P-04 | Como equipo quiero una evaluación de extremo a extremo con línea base para detectar regresiones antes de la demo | M | 8 | 2 | 4.00 |
| 4 | P-02 | Como PMO quiero validar cinco informes con comprobaciones y un juez para decidir qué revisar siempre | M | 8 | 3 | 2.67 |
| 5 | P-01 | Como jefa de proyecto quiero un borrador del informe semanal para revisarlo el viernes antes de las 13:00 | M | 10 | 5 | 2.00 |
| 6 | P-09 | Como jefa de proyecto quiero ver qué elementos del backlog contradicen las actas para corregirlos antes del informe | S | 7 | 2 | 3.50 |
| 7 | P-07 | Como responsable de producto quiero ver juntas las historias duplicadas para fusionarlas | S | 6 | 2 | 3.00 |
| 8 | P-06 | Como jefa de proyecto quiero convertir las acciones de un acta en historias para no copiarlas a mano | S | 8 | 3 | 2.67 |
| 9 | P-08 | Como PMO quiero aprobar con mi cuenta corporativa para que el registro demuestre quién decidió | S | 8 | 5 | 1.60 |
| 10 | P-10 | Como jefa de proyecto quiero la lista de acciones vencidas para reclamarlas en la reunión | C | 6 | 2 | 3.00 |
| 11 | P-11 | Como equipo quiero saber cuánto tarda con doce personas a la vez para proponer un despliegue realista | C | 5 | 2 | 2.50 |
| 12 | P-12 | Como jefa de proyecto quiero que el informe se envíe solo cada viernes para no estar pendiente | W | 4 | 3 | 1.33 |

## 3. Plan de sprints hasta el Demo Day

Un punto equivale, más o menos, a una hora de una persona.

| Sprint | Sesión | Capacidad (puntos) | Historias | Puntos usados |
| --- | --- | ---: | --- | ---: |
| 1 | 12 (viernes 18/12) | 8 | P-02, P-01 | 8 |
| 2 | 13 (lunes 21/12) | 5 | P-05, P-03, P-04 | 5 |
| 3 | 14 (martes 22/12, hasta las 10:45) | 3 | P-09 | 2 |

- **Capacidad.** Sesión 12: los dos retos suman 126 minutos, 8,4 horas entre cuatro personas. Sesión 13: 45 minutos con el asistente del equipo, 3 horas entre cuatro, más 30 minutos por persona para escribir los casos nuevos antes de clase. Sesión 14: 100 minutos, 6,7 horas, menos 25 minutos por persona para la etiqueta `v1.0`, el verificador y el ensayo, y menos 2 horas para corregir lo que falle en la evaluación.
- **Corrección del orden automático.** Solo por prioridad, el primer sprint sería P-05, P-03, P-04, P-02. P-01 quedaría fuera, aunque la práctica 12 lo exige ese día y la validación depende de él. El algoritmo no conoce las dependencias, así que las historias de la práctica 12 se planifican primero.
- **La evaluación, antes de la demo.** La práctica 13 exige los 30 casos, la línea base y los ataques, así que todas las *Must* acaban el lunes. P-09 solo se hace si la evaluación no descubre fallos más urgentes.
- **Sin margen.** Los dos primeros sprints están llenos. Si P-01 se retrasa, se recorta su alcance, no la evaluación ni la seguridad. Al acabar la sesión 12 hay que comparar los puntos previstos con los reales.
- **Después del Demo Day:** P-07, P-06, P-08, P-10, P-11. La práctica 13 ya mide la carga con 1, 4 y 8 usuarios; la historia de doce personas la amplía.

## 4. Fuera de alcance (*Won't*)

| Id | Motivo |
| --- | --- |
| P-12 | Dirección decide con ese informe y la jefa de proyecto responde de él. Mientras no esté medida la calidad, el envío es manual. |
