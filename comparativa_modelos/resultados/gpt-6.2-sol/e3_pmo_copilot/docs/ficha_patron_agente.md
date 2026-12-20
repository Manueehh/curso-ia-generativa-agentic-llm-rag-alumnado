# Ficha de patrón del agente · R3 · PMO Copilot

> Sesión 7. Una página.

## 1. Objetivo en una frase

El asistente ayuda a la Oficina de Proyectos de Atlántica Logística a convertir actas en acciones e historias conformes a su metodología, mantener el backlog con confirmación humana, detectar riesgos que requieren escalado y redactar el informe semanal, con cada acción, historia, decisión de escalado y dato del informe vinculado a su fuente.

## 2. Patrón elegido

| Opción | ¿Sirve? | Motivo |
| --- | --- | --- |
| Prompt único | No | Depende de que el usuario aporte todas las fuentes y el estado actual del backlog. |
| Workflow fijo (pasos en código) | Sí | Encaja con un informe recurrente. Cubrir también consultas y cambios requiere codificar sus variantes. |
| Enrutador (clasifica y deriva) | Sí | Puede separar tipos de encargo si cada ruta cuenta con un flujo que lo resuelva. |
| Agente con herramientas (ReAct) | Sí | Selecciona la siguiente consulta según el encargo y lo que devuelven las fuentes. |
| Planificar-ejecutar | Sí | Permite organizar encargos compuestos, con una fase adicional de planificación. |
| Multiagente | Sí | Permite repartir tareas, con coordinación adicional entre agentes. |

**Patrón elegido:** agente con herramientas (ReAct), **porque** un solo agente puede adaptar las consultas a cada acta, riesgo o encargo y detenerse para confirmar una escritura. **No elegimos uno más simple porque** las fuentes necesarias y el orden de consulta dependen de lo que se encuentre en el acta, la documentación y el backlog.

## 3. Herramientas previstas

| Herramienta | Qué hace | Solo lectura / con efectos | Sistema del cliente |
| --- | --- | --- | --- |
| `buscar_documentacion` | Recupera fragmentos numerados sobre la metodología. | Solo lectura | Documentación de Atlántica |
| `listar_actas` | Localiza las actas disponibles. | Solo lectura | Actas |
| `leer_acta` | Recupera el texto del acta para extraer y citar acuerdos. | Solo lectura | Actas |
| `listar_backlog` | Consulta elementos por estado o sprint. | Solo lectura | Backlog |
| `obtener_historia` | Verifica una historia por identificador. | Solo lectura | Backlog |
| `metricas_sprint` | Consulta puntos comprometidos y completados. | Solo lectura | Backlog |
| `historias_no_preparadas` | Identifica historias que incumplen la definición de preparado. | Solo lectura | Backlog |
| `calcular` | Realiza toda la aritmética que necesite el agente. | Solo lectura | Cálculo |
| `exposicion_riesgo` | Obtiene la exposición y determina si corresponde escalar. | Solo lectura | Evaluación de riesgos |
| `semaforo` | Obtiene el color a partir de la desviación y del peligro para un hito crítico. | Solo lectura | Seguimiento |
| `actualizar_estado` | Aplica el cambio de estado confirmado. | Con efectos | Backlog |
| `crear_historia` | Registra una historia con los campos confirmados. | Con efectos | Backlog |

## 4. Bucle

- Máximo de pasos: 6 llamadas a herramientas por encargo, incluidas las escrituras y las llamadas fallidas.
- Termina cuando el agente responde sin pedir herramientas, agota el límite o detecta que repite la misma consulta sin avanzar. La confirmación humana pausa el bucle. Al cerrar, cita las fuentes utilizadas e indica lo que queda pendiente.
- Si una herramienta falla, el error vuelve al agente como texto. Tras dos fallos, responde con la información disponible e indica qué quedó sin verificar. Si una escritura devuelve un resultado incierto, consulta primero el backlog para comprobar si se aplicó.

## 5. Puntos de intervención humana

| Momento | Qué decide la persona | Cómo se presenta |
| --- | --- | --- |
| Antes de cambiar un estado | Confirma, corrige o descarta la transición. | Identificador, estado actual, estado propuesto y fuente. |
| Antes de crear una historia | Confirma, corrige o descarta el alta. | Título, criterios, puntos, prioridad, sprint y fuente. |
| Cuando un riesgo requiere escalado | Decide cómo cursarlo. | Riesgo, probabilidad, impacto, exposición, resultado de la evaluación y fuentes. |

Cada confirmación autoriza únicamente el cambio mostrado. Si se modifica la propuesta, se solicita una nueva confirmación.

## 6. Diagrama

```mermaid
flowchart LR
    U[Usuario] --> A[Agente]
    A -->|consulta| L[Herramientas de solo lectura]
    L -->|datos y fuentes| A
    A -->|propone un cambio| H{¿Confirma la persona?}
    H -->|sí| T[Herramienta con efectos]
    T -->|resultado| A
    H -->|corrige o descarta| A
    A -->|respuesta con fuentes| U
```