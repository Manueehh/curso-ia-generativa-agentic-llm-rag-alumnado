# Ficha de patrón del agente · Asistente para la Oficina de Proyectos

> Sesión 7. Una página. Justificad cada decisión: la respuesta por defecto es «la solución más simple que funcione».

## 1. Objetivo en una frase

El asistente ayuda al PMO de Atlántica Logística a transformar actas de reunión en historias de usuario y acciones, mantener el backlog con validación humana y generar el informe de estado semanal para asegurar la trazabilidad y el control de riesgos del proyecto.

## 2. Patrón elegido

| Opción | ¿Sirve? | Motivo |
| --- | --- | --- |
| Prompt único | No | Requiere lógica condicional compleja (clasificar acta, calcular métricas, validar riesgos) y múltiples llamadas a herramientas con efectos que no caben en una sola ejecución determinista. |
| Workflow fijo (pasos en código) | No | Las tareas del usuario varían (crear historia, actualizar estado, generar informe); un flujo rígido no se adapta a la intención del usuario sin múltiples bifurcaciones complejas. |
| Enrutador (clasifica y deriva) | No | Aunque clasifica la intención, la ejecución requiere interacción con el estado del sistema (backlog) y validación humana en puntos específicos, lo que excede la simple derivación. |
| Agente con herramientas (ReAct) | Sí | Permite al modelo razonar paso a paso: leer actas, buscar documentación, calcular métricas/riesgos, proponer acciones y esperar confirmación humana antes de ejecutar cambios con efectos. |
| Planificar-ejecutar | No | El plan puede cambiar dinámicamente según los datos del backlog o la respuesta humana; la planificación previa es menos flexible que el razonamiento en tiempo real. |
| Multiagente | No | La complejidad no justifica la sobrecarga de coordinación entre agentes; un solo agente con herramientas es suficiente para las tareas definidas. |

**Patrón elegido:** Agente con herramientas (ReAct) **porque** permite la interacción dinámica con el estado del proyecto (backlog, actas, métricas) y la ejecución condicional de acciones con efectos solo tras validación humana. **No elegimos uno más simple porque** un prompt único no puede garantizar la precisión en cálculos, la adherencia a la metodología ni la seguridad de los cambios en el backlog sin validación explícita.

## 3. Herramientas previstas

| Herramienta | Qué hace | Solo lectura / con efectos | Sistema del cliente |
| --- | --- | --- | --- |
| `buscar_documentacion` | Busca en el índice RAG | Solo lectura | Documentación de Atlántica |
| `calcular` | Realiza operaciones aritméticas (ej. exposición de riesgo, puntos) | Solo lectura | Motor de cálculo interno |
| `listar_backlog` | Obtiene elementos del backlog con filtros | Solo lectura | Sistema de gestión de proyectos |
| `obtener_historia` | Detalla un elemento específico del backlog | Solo lectura | Sistema de gestión de proyectos |
| `metricas_sprint` | Obtiene puntos comprometidos y completados | Solo lectura | Sistema de gestión de proyectos |
| `historias_no_preparadas` | Identifica historias que no cumplen la definición de preparado | Solo lectura | Sistema de gestión de proyectos |
| `listar_actas` | Lista los nombres de las actas disponibles | Solo lectura | Repositorio de actas |
| `leer_acta` | Extrae el texto de un acta específica | Solo lectura | Repositorio de actas |
| `exposicion_riesgo` | Calcula probabilidad × impacto y determina si se escala | Solo lectura | Motor de gestión de riesgos |
| `semaforo` | Determina el color del semáforo según desviación y hitos | Solo lectura | Motor de reporting |
| `actualizar_estado` | Cambia el estado de una historia en el backlog | Con efectos | Sistema de gestión de proyectos |
| `crear_historia` | Crea una nueva historia de usuario en el backlog | Con efectos | Sistema de gestión de proyectos |

## 4. Bucle

- Máximo de pasos: 6
- Termina cuando: el modelo responde con el resultado final (informe, lista de acciones propuestas o confirmación de cambio) / se alcanza el máximo de pasos / se detecta un bucle infinito
- Si una herramienta falla: el error vuelve al modelo como texto; tras 2 fallos responde con lo que tiene y lo indica

## 5. Puntos de intervención humana

| Momento | Qué decide la persona | Cómo se presenta |
| --- | --- | --- |
| Antes de crear/actualizar historias | Aprueba o modifica las historias de usuario y acciones derivadas de las actas | Lista de propuestas con criterios y puntos estimados |
| Antes de ejecutar cambios en el backlog | Confirma la creación o actualización de estados en el backlog | Resumen de cambios pendientes con opción de confirmar/cancelar |
| Escalamiento de riesgos | Decide si se escala un riesgo detectado | Alerta con exposición calculada y recomendación de escala |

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