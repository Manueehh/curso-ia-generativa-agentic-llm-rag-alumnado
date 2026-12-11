# Ficha de patrón del agente · PMO Copilot (R3)

## 1. Objetivo en una frase

Ayudar a la Oficina de Proyectos a responder con fuentes, convertir actas en borradores de acciones e
historias y preparar informes de estado verificables, sin ejecutar cambios en el backlog sin aprobación.

## 2. Patrón elegido

| Opción | ¿Sirve? | Motivo |
| --- | --- | --- |
| Prompt único | No | No puede recuperar de forma fiable metodología, actas e informes ni consultar el backlog. |
| Workflow fijo | Sí, para tareas repetibles | Generar un informe semanal tiene plantilla y pasos conocidos; se implementa como flujo controlado. |
| Enrutador | Sí, como patrón principal | Distingue preguntas documentales, análisis de actas, preparación de informes y propuestas para el backlog. |
| Agente con herramientas (ReAct) | Sí, acotado | La investigación documental puede requerir búsquedas sucesivas; el agente actual tiene límite de 6 pasos. |
| Planificar-ejecutar | No por ahora | Las tareas actuales no justifican un planificador separado; las secuencias conocidas son workflows. |
| Multiagente | No | Las perspectivas y tareas son conocidas; no hay evidencia de que varios agentes mejoren el resultado frente a un workflow. |

**Patrón elegido:** enrutador hacia workflows deterministas y un agente ReAct acotado para investigación
documental, porque combina tareas de recorrido variable con otras que deben seguir una plantilla fija.
**No elegimos un agente autónomo para todo** porque elevaría coste y variabilidad, y las escrituras deben
ser aprobadas por una persona.

## 3. Herramientas previstas

| Herramienta | Qué hace | Permiso | Estado |
| --- | --- | --- | --- |
| `buscar_documentacion` | Recupera fragmentos híbridos con filtros por tipo y fecha | Solo lectura | Implementada sobre el índice saneado |
| `consultar_backlog` | Lee historias y su estado actual; no calcula métricas de sprints cerrados | Solo lectura | Prevista para la sesión 9; consulta el backlog como herramienta, no como RAG (ADR-002) |
| `cambiar_estado` | Cambia el estado de una historia | Modifica datos; requiere confirmación humana explícita | Prevista para la sesión 9; no disponible en esta versión |

La versión actual solo implementa `buscar_documentacion`. Los informes se entregan como borrador y no
hay herramienta para enviarlos; cualquier escritura del backlog queda pendiente de la sesión 9.

## 4. Bucle

- **Máximo:** 6 ciclos de decisión del modelo por petición, conforme a `AgenteReAct`.
- **Termina:** cuando el modelo responde sin solicitar otra herramienta, se alcanza el límite o se
  detecta un bucle.
- **Si falla una herramienta:** el registro devuelve `ERROR: ...` al modelo para que pueda corregir los
  argumentos. Se permite un reintento de la misma llamada (dos intentos en total); al detectar un tercer
  intento idéntico, el agente se detiene. Una escritura sin confirmación se deniega y no se reintenta.

## 5. Puntos de intervención humana

| Momento | Qué decide la persona | Cómo se presenta |
| --- | --- | --- |
| Antes de cambiar el backlog | Confirmar o rechazar el cambio de estado propuesto (ATL-IA-003 §3.5) | Se muestran la historia y el estado propuesto; sin confirmación no se ejecuta `cambiar_estado` |
| Antes de enviar información a dirección | Revisar exactitud, citas y contenido (ATL-IA-003 §3.1) | Se presenta un borrador; el asistente no lo envía por sí mismo |

## 6. Diagrama

```mermaid
flowchart TD
    U[Petición del usuario] --> G[Guardarraíl de entrada]
    G -->|bloqueada| R[Explicar el bloqueo]
    G -->|válida| E{Enrutador}
    E -->|pregunta o investigación| A[Agente ReAct acotado]
    A --> Q[Buscar en índice híbrido]
    Q --> A
    E -->|consulta de estado actual| B[Consultar backlog]
    B --> C[Respuesta con evidencia o borrador]
    E -->|informe semanal| W[Workflow: reunir fuentes y completar plantilla]
    E -->|cambio de estado| D[Preparar cambio y mostrar diferencias]
    D --> H{¿Confirma una persona? ATL-IA-003 §3.5}
    H -->|no| R
    H -->|sí| T[cambiar_estado]
    T --> V[Verificar resultado]
    W --> C
    A --> C
    V --> C
    C --> H2{¿Va dirigido a dirección?}
    H2 -->|no| F[Devolver respuesta con evidencia]
    H2 -->|sí| H3{{"Revisión de la jefa de proyecto<br/>ATL-IA-003 §3.1"}}
    H3 -->|aprueba| ENV[La persona envía el informe]
    H3 -->|pide cambios| W
    ENV --> F
```
