# Ficha de patrón del agente · Asistente PMO Atlántica Logística

## 1. Objetivo en una frase

El asistente ayuda al **Project Manager** a **convertir actas en acciones y gestionar el backlog** para conseguir **una trazabilidad completa de riesgos y estado semanal sin errores de transcripción**.

## 2. Patrón elegido

| Opción | ¿Sirve? | Motivo |
| --- | --- | --- |
| Prompt único | No | No puede consultar el estado actual del backlog ni ejecutar cambios con confirmación. |
| Workflow fijo (pasos en código) | No | La extracción de acciones de un acta es variable; no se puede predefinir una secuencia rígida de pasos. |
| Enrutador (clasifica y deriva) | No | Las tareas están interconectadas (ej. leer acta -> crear historia -> escalar riesgo); un enrutador simple no gestiona el contexto acumulado. |
| Agente con herramientas (ReAct) | Sí | Permite razonar sobre el texto del acta, consultar el backlog actual, calcular métricas y proponer acciones con efectos bajo supervisión. |
| Planificar-ejecutar | No | Añade complejidad innecesaria para tareas de extracción y actualización que requieren iteración rápida con el usuario. |
| Multiagente | No | Una sola entidad con acceso a todas las herramientas es suficiente; no hay roles distintos que requieran aislamiento. |

**Patrón elegido:** **Agente con herramientas (ReAct)** **porque** requiere combinar lectura de documentos no estructurados (actas), consulta de estado dinámico (backlog/métricas) y ejecución de cambios (crear/actualizar) con validación humana. **No elegimos uno más simple porque** un prompt único no tiene acceso a las herramientas de estado ni de escritura, y un workflow fijo no puede manejar la variabilidad semántica de las actas.

## 3. Herramientas previstas

| Herramienta | Qué hace | Solo lectura / con efectos | Sistema del cliente |
| --- | --- | --- | --- |
| `buscar_documentacion` | Busca en el índice RAG | Solo lectura | Documentación de Atlántica |
| `listar_actas` | Lista actas disponibles | Solo lectura | Sistema de reuniones |
| `leer_acta` | Obtiene texto de un acta | Solo lectura | Sistema de reuniones |
| `listar_backlog` | Consulta elementos del backlog | Solo lectura | Jira/Backlog |
| `obtener_historia` | Detalle de una historia | Solo lectura | Jira/Backlog |
| `metricas_sprint` | Puntos comprometidos/completados | Solo lectura | Jira/Backlog |
| `historias_no_preparadas` | Historias sin definición de preparado | Solo lectura | Jira/Backlog |
| `exposicion_riesgo` | Calcula exposición y escala | Solo lectura | Matriz de riesgos |
| `semaforo` | Calcula color de estado | Solo lectura | Dashboard PMO |
| `calcular` | Operaciones aritméticas | Solo lectura | Motor de cálculo |
| `crear_historia` | Crea nueva historia en backlog | Con efectos | Jira/Backlog |
| `actualizar_estado` | Cambia estado de historia | Con efectos | Jira/Backlog |

## 4. Bucle

- Máximo de pasos: **8** (se requiere más de 6 para leer acta, consultar backlog, calcular riesgos y proponer acciones).
- Termina cuando: **el modelo genera la propuesta final de acciones/historias o el informe, listo para confirmación humana.**
- Si una herramienta falla: **el error vuelve al modelo como texto; tras 2 fallos consecutivos en la misma herramienta, responde con lo que tiene y solicita intervención manual.**

## 5. Puntos de intervención humana

| Momento | Qué decide la persona | Cómo se presenta |
| --- | --- | --- |
| Antes de crear/actualizar | Aprobación de nuevas historias o cambios de estado | Lista de acciones propuestas con criterios y puntos |
| Al detectar riesgo alto | Decisión de escalar o mitigar | Alerta con exposición calculada y recomendación |
| Al generar informe | Validación de datos y conclusiones | Borrador del informe semanal con fuentes citadas |

## 6. Diagrama

```mermaid
flowchart LR
    U[Usuario] --> A[Agente]
    A -->|leer acta/consultar backlog| R[(Herramientas Lectura)]
    A -->|calcular riesgos/métricas| C[(Cálculo)]
    A -->|propone acciones| H{¿Confirma la persona?}
    H -->|sí| T[Herramientas Efectos]
    H -->|no| A
    T --> A
    A --> U
```