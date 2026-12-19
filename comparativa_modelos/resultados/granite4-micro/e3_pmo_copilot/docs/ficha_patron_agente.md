# Ficha de patrón del agente · Asistente para la Oficina de Proyectos

> Sesión 7. Una página. Justificad cada decisión: la respuesta por defecto es «la solución más simple que funcione».

## 1. Objetivo en una frase

Asistir al equipo de la Oficina de Proyectos de Atlántica Logística a convertir las actas de reunión en acciones e historias de usuario conformes a la metodología, mantener el backlog con confirmación humana para los cambios, detectar riesgos a escalar y redactar el informe de estado semanal con sus fuentes.

## 2. Patrón elegido

| Opción | ¿Sirve? | Motivo |
| --- | --- | --- |
| Prompt único | Sí | Permite una solución flexible y adaptable a las necesidades específicas de cada sesión. |
| Workflow fijo (pasos en código) | No | No permite la flexibilidad necesaria para adaptarse a las variaciones en las actas de reunión. |
| Enrutador (clasifica y deriva) | No | No es la opción más adecuada para este contexto, ya que no proporciona la flexibilidad necesaria. |
| Agente con herramientas (ReAct) | Sí | Permite la interacción con herramientas específicas y la toma de decisiones basadas en la información obtenida. |
| Planificar-ejecutar | No | No es la opción más adecuada para este contexto, ya que no permite la interacción con las herramientas necesarias. |
| Multiagente | No | No es la opción más adecuada para este contexto, ya que no proporciona la flexibilidad necesaria. |

**Patrón elegido:** Agente con herramientas (ReAct) **porque** permite la interacción con herramientas específicas y la toma de decisiones basadas en la información obtenida. **No elegimos uno más simple porque** necesitamos la flexibilidad para adaptarnos a las variaciones en las actas de reunión y mantener el backlog actualizado.

## 3. Herramientas previstas

| Herramienta | Qué hace | Solo lectura / con efectos | Sistema del cliente |
| --- | --- | --- | --- |
| `buscar_documentacion` | Busca en la documentación interna de Atlántica Logística (políticas, guías, procedimientos) y devuelve los fragmentos más relevantes numerados. | Solo lectura | Documentación de Atlántica |
| `calcular` | Calcula una expresión aritmética. Úsala siempre para hacer cuentas. | Solo lectura | Cálculo de expresiones |
| `listar_backlog(estado, sprint)` | Elementos del backlog, con filtros opcionales. | Solo lectura | Backlog de Atlántica |
| `obtener_historia(identificador)` | Un elemento del backlog. | Solo lectura | Detalles de historia |
| `metricas_sprint(sprint)` | Puntos comprometidos y completados según el backlog. | Solo lectura | Métricas de sprint |
| `historias_no_preparadas()` | Historias que no cumplen la definición de preparado. | Solo lectura | Lista de historias no preparadas |
| `listar_actas()` | Nombres de las actas disponibles. | Solo lectura | Listado de actas |
| `leer_acta(nombre)` | Texto de un acta. | Solo lectura | Texto de acta |
| `exposicion_riesgo(probabilidad, impacto)` | Exposición de un riesgo (probabilidad × impacto) y si se escala. | Solo lectura | Información de riesgo |
| `semaforo(desviacion_porcentaje, hito_critico_en_peligro)` | Color del semáforo según la desviación. | Solo lectura | Información de semáforo |
| `actualizar_estado(identificador, estado)` | Cambia el estado de una historia. ACCIÓN CON EFECTOS. | con efectos | Actualización de estado |
| `crear_historia(titulo, criterios, puntos, prioridad, sprint)` | Crea una historia. ACCIÓN CON EFECTOS. | con efectos | Creación de historia |

## 4. Bucle

- Máximo de pasos: 6
- Termina cuando: El modelo responde sin pedir herramientas / se alcanza el máximo / se detecta un bucle
- Si una herramienta falla: El error vuelve al modelo como texto; tras 2 fallos responde con lo que tiene y lo indica

## 5. Puntos de intervención humana

| Momento | Qué decide la persona | Cómo se presenta |
| --- | --- | --- |
| Revisión de las actas de reunión | Decide qué acciones e historias de usuario deben ser creadas | Se presenta como un resumen de las decisiones tomadas en la reunión |
| Actualización del backlog | Confirma o corrige las acciones e historias de usuario creadas | Se presenta como una lista de cambios a aplicar |
| Detección de riesgos | Decide si un riesgo debe ser escalado o no | Se presenta como una descripción del riesgo y la decisión tomada |
| Redacción del informe de estado semanal | Confirma el resumen de los puntos comprometidos y completados | Se presenta como un resumen de la información recopilada |

## 6. Diagrama

```mermaid
flowchart LR
    U[Usuario] --> A[Agente]
    A -->|consulta| R[(Índice RAG)]
    A -->|propone acción| H{¿Confirma la persona?}
    H -->|sí| T[Herramienta con efectos]
    H -->|no| A
    A --> U
```