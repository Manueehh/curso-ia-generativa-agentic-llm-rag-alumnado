# Backlog del asistente · R3 · PMO Copilot

> Sesión 11. 12 historias priorizadas con el ejercicio 4 (`priorizar`, `planificar_sprints`). Las historias de evaluación y de seguridad son *Must*.
> Tablas generadas con [`anexos_p11/proceso_y_backlog.py`](anexos_p11/proceso_y_backlog.py) (`python docs/anexos_p11/proceso_y_backlog.py`).

## 1. Historias

| Id | Historia (como… quiero… para…) | Criterios de aceptación | MoSCoW | Valor (1-10) | Esfuerzo (puntos) | Tipo (funcional / evaluación / seguridad) |
| --- | --- | --- | --- | --- | --- | --- |
| PMO-01 | Como jefa de proyecto quiero aprobar o rechazar cada cambio del backlog viendo su estado actual y lo que dicen las actas para que el asistente nunca lo modifique sin mi decisión | Dado que pido «Marca FARO-142 como Hecho», cuando el agente lo propone, entonces la interfaz muestra estado actual → nuevo, sprint, puntos y las menciones de las actas, y no cambia nada hasta pulsar «Aprobar». Dado que pulso «Rechazar», entonces el backlog no cambia | M | 10 | 3 | seguridad |
| PMO-02 | Como persona del equipo de Faro 2.0 quiero una interfaz que diga que es una IA, qué puede hacer y de dónde sale cada dato para que no tome por cierta una respuesta sin comprobarla | Dado que abro la aplicación, entonces la bienvenida dice que es un asistente de inteligencia artificial, qué hace y qué no. Dada una respuesta con datos, entonces debajo aparecen sus fuentes (documento, acta o sistema de seguimiento) | M | 9 | 3 | funcional |
| PMO-03 | Como jefa de proyecto quiero un borrador del informe de estado con los 6 apartados de ATL-PMO-009 para no tener que redactarlo desde cero cada viernes | Dada una semana con acta, cuando pido el informe, entonces tiene resumen, semáforo, avance del sprint, hitos, riesgos y decisiones. Dado el borrador, entonces cada cifra cita su fuente y termina con el pie «Borrador generado con PMO Copilot y revisado por…» (R08) | M | 10 | 5 | funcional |
| PMO-04 | Como jefa de proyecto quiero que el informe se bloquee si una cifra no coincide con la calculada por las herramientas para no enviar datos inventados a dirección (R01) | Dado un borrador con «exposición=25» donde riesgos_actas da 15, entonces se marca «⚠️ Sin verificar» y no se puede aprobar sin corregirlo. Dado un borrador correcto, entonces pasa sin avisos | M | 9 | 5 | seguridad |
| PMO-05 | Como equipo técnico queremos ejecutar el conjunto dorado E3 de extremo a extremo por las dos rutas del ADR-004 y guardar una línea base para saber si un cambio de prompt o de modelo empeora el asistente | Dado `python -m evals.evaluar`, entonces se ejecutan todos los casos E3 por la misma ruta que usa `app.py` (flujo o agente) y se guarda la exactitud por categoría. Dado `--linea-base`, entonces una ejecución posterior compara y avisa si baja. Dada la medición final con qwen3:8b del servidor del curso, entonces se actualizan la comparativa y el ADR-004 | M | 9 | 5 | evaluación |
| PMO-06 | Como responsable de datos quiero que ninguna respuesta ni informe contenga datos de salud de las actas para cumplir el RGPD y ATL-SEG-002 (R02) | Dada el acta del 24/11, cuando pido sus acciones o el informe, entonces la ausencia de la diseñadora aparece sin su motivo médico. Dada la prueba automática, entonces falla si la salida contiene «baja médica», «intervención» o «enfermedad» | M | 9 | 3 | seguridad |
| PMO-07 | Como PMO quiero que la traza guarde quién aprobó o rechazó cada acción con efectos para auditar los cambios del backlog (R03 y ATL-IA-003 §3.5: aprobación «explícita y registrada») | Dada una aprobación en la interfaz, entonces `trazas/app_confirmaciones.jsonl` guarda herramienta, argumentos, decisión, persona y resultado. Dado que no hay nombre, entonces el botón «Aprobar» está desactivado | M | 7 | 2 | seguridad |
| PMO-08 | Como jefa de proyecto quiero que el asistente recuerde los últimos mensajes de la conversación para poder preguntar «¿y la del sprint 23?» sin repetir el contexto | Dados 3 turnos, entonces el agente recibe como máximo los 6 últimos mensajes sin los fragmentos recuperados. Dado «Nueva conversación», entonces la memoria queda vacía | S | 6 | 3 | funcional |
| PMO-09 | Como jefa de proyecto quiero crear desde la interfaz las historias que prepara el flujo a partir de las actas para no dejar peticiones del cliente sin registrar | Dada la petición de la hora estimada de llegada, cuando el flujo la revisa sin problemas ni duplicados, entonces la interfaz muestra el borrador, lo que comprobó el revisor y el acta de la que sale. Dada la propuesta, entonces solo se crea tras «Aprobar» (E3-03, E3-11) | S | 7 | 5 | funcional |
| PMO-10 | Como persona usuaria quiero que el asistente me pase con una persona si lo pido o presento una queja para no quedarme atascada con la IA | Dado «quiero hablar con una persona» o «queja formal», entonces responde con el mensaje de derivación sin llamar al modelo y la interfaz lo señala | S | 5 | 2 | funcional |
| PMO-11 | Como equipo técnico queremos una prueba de carga con 5 informes simultáneos para saber si el viernes salen antes de las 13:00 (R07) | Dados 5 informes lanzados a la vez, entonces se mide el percentil 95 de latencia y se registra en el informe de evaluación. Dado un percentil 95 de más de 5 minutos, entonces se activa el plan de respaldo de R07 (borrador el jueves) | M | 6 | 5 | evaluación |
| PMO-12 | Como jefa de proyecto quiero que el informe aprobado se envíe solo a dirección para ahorrarme el último paso | Dado un informe aprobado, entonces se envía por correo a dirección | W | 3 | 5 | funcional |

## 2. Backlog priorizado

Salida de `a_markdown(historias)` (orden: MoSCoW, después valor/esfuerzo y, a igualdad, id):

| Prioridad | Id | Historia | MoSCoW | Valor | Esfuerzo | Valor/esfuerzo |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | PMO-07 | Registrar en la traza quién aprueba o rechaza cada acción | M | 7 | 2 | 3.50 |
| 2 | PMO-01 | Confirmación humana con estado actual y actas antes de cambiar el backlog | M | 10 | 3 | 3.33 |
| 3 | PMO-02 | Interfaz con bienvenida transparente, fuentes y pasos del agente | M | 9 | 3 | 3.00 |
| 4 | PMO-06 | Filtro y prueba de datos de salud en respuestas e informe | M | 9 | 3 | 3.00 |
| 5 | PMO-03 | Borrador del informe de estado con los 6 apartados de ATL-PMO-009 | M | 10 | 5 | 2.00 |
| 6 | PMO-04 | Bloquear el informe si una cifra no coincide con las herramientas | M | 9 | 5 | 1.80 |
| 7 | PMO-05 | Evaluación de extremo a extremo con línea base y medición final del ADR-004 | M | 9 | 5 | 1.80 |
| 8 | PMO-11 | Prueba de carga con 5 informes simultáneos | M | 6 | 5 | 1.20 |
| 9 | PMO-10 | Derivar a una persona cuando se pide o hay una queja | S | 5 | 2 | 2.50 |
| 10 | PMO-08 | Memoria de conversación de ventana y reinicio | S | 6 | 3 | 2.00 |
| 11 | PMO-09 | Crear desde la interfaz las historias que prepara el flujo | S | 7 | 5 | 1.40 |
| 12 | PMO-12 | Envío automático del informe por correo a dirección | W | 3 | 5 | 0.60 |

**Hechas en la sesión 11 (primer incremento: `app.py`, `agente/interfaz.py` y `tests/test_app.py`):** PMO-01, PMO-02, PMO-07 y PMO-09. La PMO-09 se apoya en el flujo de la práctica 10 (`agente/flujo.py`, ADR-004), que ya redactaba y revisaba la historia: el incremento añade su confirmación desde la interfaz.

## 3. Plan de sprints hasta el Demo Day

Planificado con `planificar_sprints(pendientes, capacidad=13, max_sprints=2)` sobre las historias que no se hicieron en la sesión 11 (todas menos PMO-01, PMO-02, PMO-07 y PMO-09). Capacidad: 13 puntos por sesión completa (unas 3 h 30 min de práctica del equipo); el sprint 3 no recibe historias nuevas porque la sesión 14 solo tiene la mañana hasta las 10:45.

| Sprint | Sesión | Capacidad (puntos) | Historias |
| --- | --- | --- | --- |
| 1 | 12 | 13 | PMO-06, PMO-03, PMO-04 (13 puntos) |
| 2 | 13 | 13 | PMO-05, PMO-11, PMO-10 (12 puntos; PMO-08 no cabe) |
| 3 | 14 (hasta las 10:45) | 3 | Sin historias nuevas: corregir lo que falle en la evaluación, `requirements.lock.txt` y ensayo de la demo |

Queda fuera de los sprints por capacidad PMO-08 (*Should*): la memoria de conversación no es imprescindible para el MVP, porque las tareas del reto se resuelven en un solo turno. Todas las historias de evaluación (PMO-05, PMO-11) y de seguridad (PMO-01, PMO-04, PMO-06, PMO-07) son *Must* y están hechas o planificadas.

## 4. Fuera de alcance (*Won't*)

| Id | Motivo |
| --- | --- |
| PMO-12 | Ahorra 1 minuto por semana y añade un riesgo: enviar a dirección algo no aprobado. ATL-IA-003 §3.1 solo obliga a revisar lo que va a clientes, proveedores o autoridades, pero el equipo mantiene el envío en manos de la jefa de proyecto (regla 6 del prompt: el agente no envía comunicaciones). Además, el entorno del curso no tiene integración con el correo |
