# Ficha de patrón del agente · Asistente para la Oficina de Proyectos

> Sesión 7. Una página. Justificad cada decisión: la respuesta por defecto es «la solución más simple que funcione».

## 1. Objetivo en una frase
El asistente ayuda a la Oficina de Proyectos de Atlántica Logística a convertir actas de reunión en acciones e historias de usuario conformes a la metodología, mantener el backlog con confirmación humana para los cambios, detectar riesgos a escalar y redactar el informe de estado semanal con sus fuentes, para conseguir que el backlog y el informe semanal reflejen la realidad del proyecto sin intervención manual repetitiva.

## 2. Patrón elegido
| Opción | ¿Sirve? | Motivo |
| --- | --- | --- |
| Prompt único | No | Necesita consultar documentación, backlog, métricas y actas en tiempo real; no puede responder con conocimiento estático. |
| Workflow fijo (pasos en código) | Parcial | Los pasos son conocidos, pero la secuencia depende de lo que encuentre en las actas y del estado del backlog; un flujo rígido no se adapta. |
| Enrutador (clasifica y deriva) | No | No hay subtareas claramente separadas que derivar a agentes distintos; es una sola tarea con herramientas. |
| Agente con herramientas (ReAct) | Sí | El agente decide qué herramienta usar según la consulta (leer acta, buscar documentación, listar backlog, calcular, etc.) y encadena resultados. |
| Planificar-ejecutar | Parcial | Podría servir para tareas largas, pero el encargo es de una página y el agente puede resolverlo en pocos pasos con ReAct. |
| Multiagente | No | No hay especialización clara que justifique varios agentes; añade complejidad sin beneficio. |

**Patrón elegido:** Agente con herramientas (ReAct) **porque** el flujo depende de los datos encontrados en cada acta y en el backlog, y el agente necesita decidir qué consultar y en qué orden. **No elegimos uno más simple porque** un prompt único no puede acceder a datos en tiempo real ni ejecutar acciones con efectos; un workflow fijo no se adapta a la variabilidad de las actas.

## 3. Herramientas previstas
| Herramienta | Qué hace | Solo lectura / con efectos | Sistema del cliente |
| --- | --- | --- | --- |
| `buscar_documentacion` | Busca en el índice RAG | Solo lectura | Documentación de Atlántica |
| `calcular` | Calcula expresiones aritméticas | Solo lectura | — |
| `listar_backlog` | Lista elementos del backlog con filtros | Solo lectura | Backlog de Atlántica |
| `obtener_historia` | Obtiene un elemento del backlog | Solo lectura | Backlog de Atlántica |
| `metricas_sprint` | Puntos comprometidos y completados | Solo lectura | Backlog de Atlántica |
| `historias_no_preparadas` | Historias que no cumplen la definición de preparado | Solo lectura | Backlog de Atlántica |
| `listar_actas` | Nombres de las actas disponibles | Solo lectura | Actas de Atlántica |
| `leer_acta` | Texto de un acta | Solo lectura | Actas de Atlántica |
| `exposicion_riesgo` | Exposición de un riesgo (probabilidad × impacto) y si se escala | Solo lectura | — |
| `semaforo` | Color del semáforo según desviación | Solo lectura | — |
| `actualizar_estado` | Cambia el estado de una historia | Con efectos | Backlog de Atlántica |
| `crear_historia` | Crea una historia | Con efectos | Backlog de Atlántica |

## 4. Bucle
- Máximo de pasos: 6
- Termina cuando: el modelo responde sin pedir herramientas / se alcanza el máximo / se detecta un bucle
- Si una herramienta falla: el error vuelve al modelo como texto; tras 2 fallos responde con lo que tiene y lo indica

## 5. Puntos de intervención humana
| Momento | Qué decide la persona | Cómo se presenta |
| --- | --- | --- |
| Antes de `actualizar_estado` | Confirmar el cambio de estado de una historia | El agente propone el cambio y espera confirmación explícita |
| Antes de `crear_historia` | Confirmar la creación de una historia | El agente propone la historia (título, criterios, puntos, prioridad, sprint) y espera confirmación explícita |
| Antes de escalar un riesgo | Confirmar si se escala | El agente presenta la exposición del riesgo y la recomendación de escalar; la persona decide |
| Antes de enviar el informe semanal | Confirmar el contenido final | El agente presenta el informe con sus fuentes; la persona lo revisa y aprueba |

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