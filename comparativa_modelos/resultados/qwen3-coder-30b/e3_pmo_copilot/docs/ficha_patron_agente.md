# Ficha de patrón del agente · <reto>

## 1. Objetivo en una frase

El asistente ayuda a la Oficina de Proyectos a convertir actas de reunión en acciones y historias de usuario, mantener el backlog, detectar riesgos y redactar el informe de estado semanal.

## 2. Patrón elegido

| Opción | ¿Sirve? | Motivo |
| --- | --- | --- |
| Prompt único | No | No permite estructurar el proceso ni manejar interacciones complejas |
| Workflow fijo (pasos en código) | No | No permite adaptación a casos variables ni interacción con el entorno |
| Enrutador (clasifica y deriva) | No | No cubre la necesidad de ejecución de acciones ni de gestión de estados |
| Agente con herramientas (ReAct) | Sí | Permite interacción con herramientas y toma de decisiones basada en resultados |
| Planificar-ejecutar | Sí | Permite planificar acciones y ejecutarlas con herramientas, ideal para el flujo de trabajo |
| Multiagente | No | No es necesario para el alcance del reto |

**Patrón elegido:** *Planificar-ejecutar* **porque** permite estructurar el proceso de trabajo en tareas planificadas y ejecutarlas con herramientas, adaptándose a las necesidades del flujo de trabajo de la Oficina de Proyectos. **No elegimos uno más simple porque** el reto requiere interacción con múltiples herramientas y toma de decisiones basada en datos, lo cual no se puede lograr con un prompt único ni con un workflow fijo.

## 3. Herramientas previstas

| Herramienta | Qué hace | Solo lectura / con efectos | Sistema del cliente |
| --- | --- | --- | --- |
| `buscar_documentacion` | Busca en el índice RAG | Solo lectura | Documentación de Atlántica |
| `listar_actas` | Enumera actas disponibles | Solo lectura | Sistema de actas |
| `leer_acta` | Lee el contenido de una acta | Solo lectura | Sistema de actas |
| `crear_historia` | Crea una historia de usuario | Con efectos | Sistema de backlog |
| `actualizar_estado` | Cambia el estado de una historia | Con efectos | Sistema de backlog |
| `listar_backlog` | Muestra elementos del backlog | Solo lectura | Sistema de backlog |
| `obtener_historia` | Obtiene una historia por ID | Solo lectura | Sistema de backlog |
| `metricas_sprint` | Muestra puntos comprometidos y completados | Solo lectura | Sistema de backlog |
| `historias_no_preparadas` | Muestra historias no preparadas | Solo lectura | Sistema de backlog |
| `exposicion_riesgo` | Calcula exposición de un riesgo | Solo lectura | Sistema de gestión de riesgos |
| `semaforo` | Determina color del semáforo | Solo lectura | Sistema de control de proyectos |

## 4. Bucle

- Máximo de pasos: <6>
- Termina cuando: <el modelo responde sin pedir herramientas / se alcanza el máximo / se detecta un bucle>
- Si una herramienta falla: <el error vuelve al modelo como texto; tras 2 fallos responde con lo que tiene y lo indica>

## 5. Puntos de intervención humana

| Momento | Qué decide la persona | Cómo se presenta |
| --- | --- | --- |
| Creación de historias de usuario | Confirmar o modificar el título, criterios de aceptación, puntos, prioridad y sprint | Pregunta al modelo si se desea confirmar o modificar los datos |
| Actualización de estado de historias | Confirmar o rechazar cambios de estado | Pregunta al modelo si se desea aplicar el cambio |
| Escalado de riesgos | Confirmar o rechazar la escalada de un riesgo | Pregunta al modelo si se desea escalar el riesgo |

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