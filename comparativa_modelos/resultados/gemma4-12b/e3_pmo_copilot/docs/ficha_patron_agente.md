# Ficha de patrón del agente · Asistente PMO Copilot

> Sesión 7. Una página. Justificad cada decisión: la respuesta por defecto es «la solución más simple que funcione».

## 1. Objetivo en una frase

El asistente ayuda a la Oficina de Proyectos a transformar actas de reunión en historias de usuario y acciones para mantener el backlog actualizado y generar informes de estado precisos.

## 2. Patrón elegido

| Opción | ¿Sirve? | Motivo |
| --- | --- | --- |
| Prompt único | No | Requiere múltiples pasos de razonamiento y uso de herramientas externas. |
| Workflow fijo | No | La interpretación de las actas y la detección de riesgos requieren razonamiento dinámico. |
| Enrutador | No | No es una tarea de clasificación, sino de ejecución de tareas complejas. |
| Agente con herramientas (ReAct) | Sí | Permite razonar sobre el contenido de las actas, decidir qué herramientas usar y ejecutar acciones secuenciales. |
| Planificar-ejecutar | No | La complejidad de las tareas es baja para requerir un planificador previo complejo. |
| Multiagente | No | Un solo agente con acceso a las herramientas necesarias es suficiente para este flujo. |

**Patrón elegido:** Agente con herramientas (ReAct) **porque** necesita interpretar texto no estructurado (actas), consultar la documentación de Atlántica Logística y ejecutar acciones de actualización en el backlog de forma iterativa. **No elegimos uno más simple porque** un prompt único no puede gestionar la actualización de estados ni la consulta de métricas de forma fiable.

## 3. Herramientas previstas

| Herramienta | Qué hace | Solo lectura / con efectos | Sistema del cliente |
| --- | --- | --- | --- |
| `buscar_documentacion` | Busca en el índice RAG | Solo lectura | Documentación de Atlántica |
| `calcular` | Realiza operaciones aritméticas | Solo lectura | Sistema del cliente |
| `listar_backlog` | Filtra y muestra elementos del backlog | Solo lectura | Sistema del cliente |
| `obtener_historia` | Recupera detalles de una historia | Solo lectura | Sistema del cliente |
| `metricas_sprint` | Obtiene puntos comprometidos y completados | Solo lectura | Sistema del cliente |
| `historias_no_preparadas` | Lista historias sin cumplir definición de preparado | Solo lectura | Sistema del cliente |
| `listar_actas` | Lista nombres de actas disponibles | Solo lectura | Sistema del cliente |
| `leer_acta` | Recupera el texto de una acta específica | Solo lectura | Sistema del cliente |
| `exposicion_riesgo` | Calcula riesgo y determina escalado | Solo lectura | Sistema del cliente |
| `semaforo` | Determina color según desviación y hitos | Solo lectura | Sistema del cliente |
| `actualizar_estado` | Cambia el estado de una historia | Con efectos | Sistema del cliente |
| `crear_historia` | Registra nueva historia en el backlog | Con efectos | Sistema del cliente |

## 4. Bucle

- Máximo de pasos: 10
- Termina cuando: el modelo responde sin pedir herramientas / se alcanza el máximo / se detecta un bucle
- Si una herramienta falla: el error vuelve al modelo como texto; tras 2 fallos responde con lo que tiene y lo indica

## 5. Puntos de intervención humana

| Momento | Qué decide la persona | Cómo se presenta |
| --- | --- | --- |
| Antes de actualizar el backlog | Confirma la creación o cambio de estado de una historia | El agente presenta la historia propuesta y pide confirmación explícita. |
| Antes de enviar el informe | Valida el contenido del informe de estado semanal | El agente presenta el borrador del informe con sus fuentes para aprobación. |

## 6. Diagrama

```mermaid
flowchart LR
    U[Usuario] --> A[Agente]
    A -->|consulta| R[(Índice RAG / Backlog)]
    A -->|propone acción| H{¿Confirma la persona?}
    H -->|sí| T[Herramienta con efectos]
    H -->|no| A
    A --> U
```