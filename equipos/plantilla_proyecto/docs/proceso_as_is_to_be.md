# Proceso AS-IS / TO-BE · R3 · PMO Copilot

> Sesión 11. Proceso modelado con `Proceso` y `Paso` del ejercicio 1. El TO-BE no tiene avisos (`avisos(to_be) == []`).
> Diagramas y comparación generados con [`anexos_p11/proceso_y_backlog.py`](anexos_p11/proceso_y_backlog.py) (`python docs/anexos_p11/proceso_y_backlog.py`).

## 1. Proceso

| Elemento | Valor |
| --- | --- |
| Proceso | Informe de estado semanal de Faro 2.0 a dirección |
| Desde / hasta | Desde el acta de la reunión de seguimiento de la semana (martes) hasta el informe enviado a dirección (viernes antes de las 13:00, ATL-PMO-009 §4) |
| Quién lo hace hoy | La jefa de proyecto (Lucía Prieto), sola y a mano: actas en Markdown, backlog en la herramienta de seguimiento y riesgos en una tabla |
| Fuentes de los tiempos (documentos, experiencia) | AS-IS: estimación del equipo a partir de la estructura del informe (ATL-PMO-009 §4 y §5), del informe del 20/11 y de las 4 actas de noviembre (una por semana). TO-BE: latencias medidas en las prácticas 8, 9 y 10 (`evals/resultados_s08.json`, `resultados_s09.json` y `comparativa_frameworks.md`), redondeadas al minuto e incluyendo la espera |

## 2. AS-IS

| Paso | Responsable | Tipo (manual / automatico / ia / control_humano) | Minutos |
| --- | --- | --- | --- |
| Localizar y leer el acta de la semana y la anterior | Jefa de proyecto | manual | 25 |
| Extraer acciones con responsable y fecha | Jefa de proyecto | manual | 15 |
| Actualizar estados del backlog según el acta | Jefa de proyecto | manual | 15 |
| Calcular puntos comprometidos y completados del sprint | Jefa de proyecto | manual | 20 |
| Actualizar riesgos: P, I, exposición y escalado | Jefa de proyecto | manual | 20 |
| Calcular semáforo de plazo, coste y alcance | Jefa de proyecto | manual | 10 |
| Redactar el informe con los 6 apartados | Jefa de proyecto | manual | 45 |
| Revisar y enviar a dirección | Jefa de proyecto | manual + control_humano | 10 |

```mermaid
flowchart LR
    P1["Localizar y leer el acta de la semana y la anterior · Jefa de proyecto · 25 min"]
    P2["Extraer acciones con responsable y fecha · Jefa de proyecto · 15 min"]
    P3["Actualizar estados del backlog según el acta · Jefa de proyecto · 15 min"]
    P4["Calcular puntos comprometidos y completados del sprint · Jefa de proyecto · 20 min"]
    P5["Actualizar riesgos: P, I, exposición y escalado · Jefa de proyecto · 20 min"]
    P6["Calcular semáforo de plazo, coste y alcance · Jefa de proyecto · 10 min"]
    P7["Redactar el informe con los 6 apartados · Jefa de proyecto · 45 min"]
    P8["Revisar y enviar a dirección · Jefa de proyecto · 10 min ✋"]
    P1 --> P2
    P2 --> P3
    P3 --> P4
    P4 --> P5
    P5 --> P6
    P6 --> P7
    P7 --> P8
```

## 3. TO-BE con el asistente

| Paso | Responsable | Tipo (manual / automatico / ia / control_humano) | Minutos |
| --- | --- | --- | --- |
| Extraer acciones y riesgos del acta con fuentes (flujo LangGraph: extractor y revisor, ADR-004) | PMO Copilot | ia | 2 |
| Calcular avance del sprint (`metricas_sprint`, API del backlog) | Sistema de seguimiento | automatico | 1 |
| Calcular exposición, escalado y semáforo (`exposicion_riesgo`, `semaforo`) | Herramientas PMO | automatico | 1 |
| Proponer cambios de estado del backlog según el acta (agente ReAct) | PMO Copilot | ia | 1 |
| Aprobar o rechazar cada cambio (con estado actual y actas a la vista) | Jefa de proyecto | manual + control_humano | 5 |
| Aplicar los cambios aprobados (`actualizar_estado`) | Sistema de seguimiento | automatico | 1 |
| Redactar borrador del informe con fuentes (agente ReAct; historia PMO-03) | PMO Copilot | ia | 3 |
| Revisar cifras y fuentes, corregir y aprobar | Jefa de proyecto | manual + control_humano | 25 |
| Enviar a dirección | Correo | automatico | 1 |

```mermaid
flowchart LR
    P1(["Extraer acciones y riesgos del acta con fuentes · PMO Copilot · 2 min"])
    P2[["Calcular avance del sprint · Sistema de seguimiento · 1 min"]]
    P3[["Calcular exposición, escalado y semáforo · Herramientas PMO · 1 min"]]
    P4(["Proponer cambios de estado del backlog · PMO Copilot · 1 min"])
    P5["Aprobar o rechazar cada cambio · Jefa de proyecto · 5 min ✋"]
    P6[["Aplicar los cambios aprobados · Sistema de seguimiento · 1 min"]]
    P7(["Redactar borrador del informe con fuentes · PMO Copilot · 3 min"])
    P8["Revisar cifras y fuentes, corregir y aprobar · Jefa de proyecto · 25 min ✋"]
    P9[["Enviar a dirección · Correo · 1 min"]]
    P1 --> P2
    P2 --> P3
    P3 --> P4
    P4 --> P5
    P5 --> P6
    P6 --> P7
    P7 --> P8
    P8 --> P9
```

Avisos del TO-BE: `[]` (ninguno). Los tres pasos de IA tienen después un control humano y los dos controles los hace la jefa de proyecto (paso manual).

## 4. Comparación

| Antes (min) | Después (min) | Ahorro (min) | Ahorro (%) | Pasos de IA | Controles humanos |
| --- | --- | --- | --- | --- | --- |
| 160 | 40 | 120 | 75.0 | 3 | 2 |

Solo el 25 % del tiempo del TO-BE es automático (`porcentaje_automatizado(to_be) == 25.0`): el 75 % restante es revisión y aprobación de la jefa de proyecto. El ahorro viene de dejar de leer, contar y redactar, no de quitar a la persona del proceso.

El envío a dirección es automático solo **después** de la aprobación del paso 8. Hoy el asistente no envía correos (historia PMO-12, *Won't*): en este incremento la jefa de proyecto copia el informe aprobado y lo envía ella.

## 5. Supuestos

1. **Revisión humana de 25 min (frente a 10 en el AS-IS).** Sube porque ya no revisa un texto que ha escrito ella, sino uno ajeno: tiene que comprobar cada cifra (puntos, exposiciones, semáforo) contra su fuente y corregir lo marcado como «⚠️ Sin verificar». Es una estimación: la mediremos en la sesión 13 cronometrando la revisión del caso E3-08 («Redacta el informe de estado del viernes 27 de noviembre»). Si pasa de unos 60 min, el ahorro desaparecería y habría que replantear el TO-BE.
2. **Los pasos de IA tardan lo medido en las prácticas 8 a 10** (de 8 a 65 s por consulta del agente ReAct y unos 15 s de media por caso en el flujo LangGraph, `comparativa_frameworks.md`), con el servidor de modelos y la API del backlog disponibles. Las cifras del flujo son de granite4:micro: falta la medición final con qwen3:8b (ADR-004). Si el backlog no responde, el agente degrada sin dar cifras (práctica 9) y los pasos 2 y 6 vuelven a ser manuales (unos 35 min más).
3. **Los tiempos del AS-IS son una estimación del equipo**, no una medición: no hemos podido entrevistar a quien hace el informe. Suponen una sola reunión de seguimiento por semana (como en las 4 actas de noviembre), un único proyecto y unos 3 cambios de estado del backlog por semana (5 min de aprobación). Con más proyectos por jefa de proyecto, el ahorro se multiplica, pero también la revisión.
