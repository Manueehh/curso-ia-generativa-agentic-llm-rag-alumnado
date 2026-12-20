# Ficha de patrón del agente · <reto>

> Sesión 7. Una página. Justificad cada decisión: la respuesta por defecto es «la solución más simple que funcione».

## 1. Objetivo en una frase

El asistente ayuda a la Oficina de Proyectos a convertir las actas de reunión en acciones e historias de usuario para conseguir un backlog actualizado y un informe de estado semanal con riesgos identificados.

## 2. Patrón elegido

| Opción | ¿Sirve? | Motivo |
| --- | --- | --- |
| Prompt único | No | No permite automatizar la conversión de actas en historias ni gestionar el backlog |
| Workflow fijo (pasos en código) | Sí | Permite estructurar la conversión de actas en historias y la gestión del backlog |
| Enrutador (clasifica y deriva) | No | No es necesario clasificar, solo procesar |
| Agente con herramientas (ReAct) | Sí | Permite usar herramientas para leer actas, crear historias y gestionar el backlog |
| Planificar-ejecutar | No | No se requiere planificación, solo ejecución automatizada |
| Multiagente | No | No se necesita coordinación entre agentes |

**Patrón elegido:** Agente con herramientas (ReAct) **porque** permite integrar herramientas para leer actas, crear historias y gestionar el backlog. **No elegimos uno más simple porque** la conversión de actas en historias y la gestión del backlog requieren múltiples pasos y validaciones.

## 3. Herramientas previstas

| Herramienta | Qué hace | Solo lectura / con efectos | Sistema del cliente |
| --- | --- | --- | --- |
| `leer_acta` | Lee el contenido de una acta | Solo lectura | Actas de reunión |
| `crear_historia` | Crea una historia de usuario en el backlog | Con efectos | Backlog de proyectos |
| `listar_backlog` | Lista las historias del backlog | Solo lectura | Backlog de proyectos |
| `actualizar_estado` | Cambia el estado de una historia | Con efectos | Backlog de proyectos |
| `exposicion_riesgo` | Calcula la exposición de un riesgo | Solo lectura | Gestión de riesgos |
| `metricas_sprint` | Calcula métricas de un sprint | Solo lectura | Gestión de sprints |
| `historias_no_preparadas` | Identifica historias no preparadas | Solo lectura | Gestión de backlog |

## 4. Bucle

- Máximo de pasos: 6
- Termina cuando: el modelo responde sin pedir herramientas / se alcanza el máximo / se detecta un bucle
- Si una herramienta falla: el error vuelve al modelo como texto; tras 2 fallos responde con lo que tiene y lo indica

## 5. Puntos de intervención humana

| Momento | Qué decide la persona | Cómo se presenta |
| --- | --- | --- |
| Confirmación de la creación de una historia | La persona confirma si la historia es válida | Mensaje de confirmación |
| Aprobación de la actualización del estado de una historia | La persona confirma si el estado se actualiza | Mensaje de confirmación |
| Validación de la exposición de un riesgo | La persona decide si el riesgo se escala | Mensaje de confirmación |

## 6. Diagrama

```mermaid
flowchart LR
    U[Usuario] --> A[Agente]
    A -->|leer acta| L[Leer acta]
    L -->|extraer acciones| C[Crear historia]
    C -->|confirmar| H{¿Confirma la persona?}
    H -->|sí| T[Crear historia]
    H -->|no| A
    A -->|listar backlog| B[Listar backlog]
    B -->|actualizar estado| E[Actualizar estado]
    E -->|confirmar| H{¿Confirma la persona?}
    H -->|sí| T[Actualizar estado]
    H -->|no| A
    A -->|generar informe| I[Generar informe de estado]
    I --> U
```