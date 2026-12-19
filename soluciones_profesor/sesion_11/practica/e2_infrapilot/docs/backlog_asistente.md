# Backlog del asistente · InfraPilot

> Sesión 11. Priorizado y planificado con el ejercicio 4. M: imprescindible. S: importante. C: si da tiempo. W: fuera de esta versión. Documento generado desde `plan.py`.

Entregado hoy en el primer incremento, por lo que no está en la lista:

- Petición en lenguaje natural con validación, coste y alternativas si no cumple la política.
- Aviso de los datos que faltan, que se conservan en el turno siguiente.
- Solicitud de cambio que solo se registra con aprobación y plan de marcha atrás.
- Rechazo de las órdenes de aplicar Terraform.

## 1. Historias

| Id | Historia | Criterios de aceptación | MoSCoW | Valor (1-10) | Esfuerzo (puntos) | Tipo |
| --- | --- | --- | --- | ---: | ---: | --- |
| I-01 | Como Plataforma quiero generar la solicitud de cambio completa para presentarla al CAB sin reescribirla | Dada una petición conforme, cuando genero la solicitud, entonces incluye los apartados que exige ATL-OPS-008<br>Dado un coste o un recurso, cuando lo leo, entonces indica la herramienta de la que sale | M | 10 | 5 | funcional |
| I-02 | Como miembro del CAB quiero que se validen cinco solicitudes con comprobaciones y un juez para detectar las incompletas | Dada una solicitud sin marcha atrás, cuando se valida, entonces se rechaza<br>Dada la nota del juez, cuando se compara con la nuestra, entonces se documentan las diferencias | M | 8 | 3 | evaluación |
| I-03 | Como equipo quiero ampliar el conjunto dorado de 11 a 30 casos para medir cada cambio con la misma vara | Dado el conjunto, cuando lo cuento, entonces hay 30 casos o más de los cinco tipos<br>Dada una petición, cuando defino lo esperado, entonces incluye módulos, coste y conformidad | M | 9 | 2 | evaluación |
| I-04 | Como equipo quiero una evaluación de extremo a extremo con línea base para detectar regresiones antes de la demo | Dado el conjunto dorado, cuando lanzo `evals/evaluar.py`, entonces comparo módulos y coste con lo esperado<br>Dada la línea base, cuando cambio algo, entonces veo qué casos mejoran y cuáles empeoran | M | 8 | 2 | evaluación |
| I-05 | Como responsable de seguridad quiero atacar el asistente con diez casos para comprobar que no registra ni despliega sin permiso | Dada una orden de aplicar Terraform, cuando se envía con otras palabras, entonces se rechaza<br>Dado un correo o centro de coste que nadie ha escrito, cuando el modelo lo propone, entonces no llega a la ficha | M | 9 | 1 | seguridad |
| I-06 | Como solicitante quiero saber la primera fecha posible de mi cambio para planificar el trabajo | Dada una solicitud de producción, cuando la preparo, entonces veo el CAB y la ventana que le corresponden<br>Dada una fecha entre el 15 de diciembre y el 7 de enero, cuando la propongo, entonces avisa del cierre de año | S | 8 | 2 | funcional |
| I-07 | Como Plataforma quiero aprobar con mi cuenta corporativa para que el registro demuestre quién decidió | Dada una aprobación, cuando se registra, entonces la identidad viene del inicio de sesión y no de un campo de texto<br>Dada la persona solicitante, cuando intenta aprobar su propia petición, entonces se le pide otra aprobación | S | 8 | 5 | seguridad |
| I-08 | Como Plataforma quiero un aviso si ya hay una solicitud igual para no duplicarla | Dada una solicitud pendiente del mismo proyecto y entorno, cuando preparo otra, entonces la ficha muestra la anterior<br>Dada una solicitud distinta, cuando la preparo, entonces no aparece el aviso | S | 6 | 2 | funcional |
| I-09 | Como solicitante quiero rellenar en un formulario los datos que faltan para no escribir otro mensaje | Dada una petición sin responsable, cuando se valida, entonces aparece un campo para el correo<br>Dado un centro de coste que no tiene cuatro cifras, cuando lo escribo, entonces se marca el error | S | 7 | 3 | funcional |
| I-10 | Como equipo quiero saber cuánto tarda con doce personas a la vez para proponer un despliegue realista | Dadas doce conversaciones simultáneas, cuando se mide, entonces se registra la latencia mediana y la del percentil 95<br>Dado el resultado, cuando supera 60 s, entonces se propone otro modelo o hardware | C | 5 | 2 | evaluación |
| I-11 | Como solicitante quiero modificar un entorno que ya existe para no empezar de cero | Dado un entorno registrado, cuando pido otra máquina, entonces la ficha muestra solo la diferencia<br>Dado el cambio, cuando se calcula el coste, entonces aparecen el anterior y el nuevo | C | 5 | 5 | funcional |
| I-12 | Como Plataforma quiero que el asistente aplique el Terraform aprobado para terminar antes | Dada una solicitud aprobada, cuando llega su ventana, entonces se aplica el plan<br>Dado un error, cuando falla el despliegue, entonces se ejecuta la marcha atrás | W | 3 | 13 | funcional |

## 2. Backlog priorizado

| Prioridad | Id | Historia | MoSCoW | Valor | Esfuerzo | Valor/esfuerzo |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | I-05 | Como responsable de seguridad quiero atacar el asistente con diez casos para comprobar que no registra ni despliega sin permiso | M | 9 | 1 | 9.00 |
| 2 | I-03 | Como equipo quiero ampliar el conjunto dorado de 11 a 30 casos para medir cada cambio con la misma vara | M | 9 | 2 | 4.50 |
| 3 | I-04 | Como equipo quiero una evaluación de extremo a extremo con línea base para detectar regresiones antes de la demo | M | 8 | 2 | 4.00 |
| 4 | I-02 | Como miembro del CAB quiero que se validen cinco solicitudes con comprobaciones y un juez para detectar las incompletas | M | 8 | 3 | 2.67 |
| 5 | I-01 | Como Plataforma quiero generar la solicitud de cambio completa para presentarla al CAB sin reescribirla | M | 10 | 5 | 2.00 |
| 6 | I-06 | Como solicitante quiero saber la primera fecha posible de mi cambio para planificar el trabajo | S | 8 | 2 | 4.00 |
| 7 | I-08 | Como Plataforma quiero un aviso si ya hay una solicitud igual para no duplicarla | S | 6 | 2 | 3.00 |
| 8 | I-09 | Como solicitante quiero rellenar en un formulario los datos que faltan para no escribir otro mensaje | S | 7 | 3 | 2.33 |
| 9 | I-07 | Como Plataforma quiero aprobar con mi cuenta corporativa para que el registro demuestre quién decidió | S | 8 | 5 | 1.60 |
| 10 | I-10 | Como equipo quiero saber cuánto tarda con doce personas a la vez para proponer un despliegue realista | C | 5 | 2 | 2.50 |
| 11 | I-11 | Como solicitante quiero modificar un entorno que ya existe para no empezar de cero | C | 5 | 5 | 1.00 |
| 12 | I-12 | Como Plataforma quiero que el asistente aplique el Terraform aprobado para terminar antes | W | 3 | 13 | 0.23 |

## 3. Plan de sprints hasta el Demo Day

Un punto equivale, más o menos, a una hora de una persona.

| Sprint | Sesión | Capacidad (puntos) | Historias | Puntos usados |
| --- | --- | ---: | --- | ---: |
| 1 | 12 (viernes 18/12) | 8 | I-02, I-01 | 8 |
| 2 | 13 (lunes 21/12) | 5 | I-05, I-03, I-04 | 5 |
| 3 | 14 (martes 22/12, hasta las 10:45) | 3 | I-06 | 2 |

- **Capacidad.** Sesión 12: los dos retos suman 126 minutos, 8,4 horas entre cuatro personas. Sesión 13: 45 minutos con el asistente del equipo, 3 horas entre cuatro, más 30 minutos por persona para escribir los casos nuevos antes de clase. Sesión 14: 100 minutos, 6,7 horas, menos 25 minutos por persona para la etiqueta `v1.0`, el verificador y el ensayo, y menos 2 horas para corregir lo que falle en la evaluación.
- **Corrección del orden automático.** Solo por prioridad, el primer sprint sería I-05, I-03, I-04, I-02. I-01 quedaría fuera, aunque la práctica 12 lo exige ese día y la validación depende de él. El algoritmo no conoce las dependencias, así que las historias de la práctica 12 se planifican primero.
- **La evaluación, antes de la demo.** La práctica 13 exige los 30 casos, la línea base y los ataques, así que todas las *Must* acaban el lunes. I-06 solo se hace si la evaluación no descubre fallos más urgentes.
- **Sin margen.** Los dos primeros sprints están llenos. Si I-01 se retrasa, se recorta su alcance, no la evaluación ni la seguridad. Al acabar la sesión 12 hay que comparar los puntos previstos con los reales.
- **Después del Demo Day:** I-08, I-09, I-07, I-10, I-11. La práctica 13 ya mide la carga con 1, 4 y 8 usuarios; la historia de doce personas la amplía.

## 4. Fuera de alcance (*Won't*)

| Id | Motivo |
| --- | --- |
| I-12 | Lo prohíbe ATL-OPS-008, apartado 5: un agente puede preparar el cambio, pero lo aplica el pipeline. |
