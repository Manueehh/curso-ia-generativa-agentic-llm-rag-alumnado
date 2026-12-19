# Ficha de patrón del agente · <reto>

> Sesión 7. Una página. Justificad cada decisión: la respuesta por defecto es «la solución más simple que funcione».

## 1. Objetivo en una frase

<El asistente ayuda al equipo de Desarrollo de Atlántica a resolver dudas sobre la guía de estilo y la arquitectura de referencia, revisar código y proponer pruebas unitarias, asegurando la coherencia y calidad del código en el proyecto de IA generativa.>

## 2. Patrón elegido

| Opción | ¿Sirve? | Motivo |
| --- | --- | --- |
| Prompt único | Sí | Permite una solución rápida y directa sin necesidad de complejidad. |
| Workflow fijo (pasos en código) | No | Requeriría definir un flujo de trabajo predefinido que podría no adaptarse a las necesidades cambiantes. |
| Enrutador (clasifica y deriva) | No | Introduce una capa de complejidad innecesaria para este escenario. |
| Agente con herramientas (ReAct) | Sí | Permite una interacción dinámica y eficiente con el conocimiento disponible. |
| Planificar-ejecutar | No | No se ajusta al objetivo de resolver dudas en tiempo real. |
| Multiagente | No | Excesiva complejidad para una tarea sencilla de consulta. |

**Patrón elegido:** Agente con herramientas (ReAct) **porque** permite una interacción dinámica y eficiente con el conocimiento disponible de la documentación y código de Atlántica. **No elegimos uno más simple porque** necesitamos la capacidad de acceder a herramientas específicas para revisar código y proponer pruebas unitarias.

## 3. Herramientas previstas

| Herramienta | Qué hace | Solo lectura / con efectos | Sistema del cliente |
| --- | --- | --- | --- |
| `buscar_documentacion` | Busca en el índice RAG | Solo lectura | Documentación de Atlántica |
| `leer_fichero` | Lee un fichero Python del repositorio | Solo lectura | Código fuente del proyecto |
| `comprobar_estilo` | Comprueba un código contra la guía de estilo | Solo lectura | Código fuente |
| `ejecutar_pruebas` | Ejecuta pruebas unitarias contra una copia aislada del repositorio | Solo lectura | Código fuente |
| `calcular_tarifa` | Calcula el precio de un envío con el código actual | Solo lectura | Datos de precios |

## 4. Bucle

- Máximo de pasos: 6
- Termina cuando: el modelo responde sin pedir herramientas o se alcanza el máximo de pasos.
- Si una herramienta falla: el error vuelve al modelo como texto; tras 2 fallos responde con lo que tiene y lo indica.

## 5. Puntos de intervención humana

| Momento | Qué decide la persona | Cómo se presenta |
| --- | --- | --- |
| Revisión de código | Comprueba si el código sigue la guía de estilo y propone mejoras | Pregunta sobre la guía de estilo o la arquitectura |
| Propuesta de pruebas | Solicita pruebas unitarias para un nuevo módulo o función | Pregunta sobre las pruebas unitarias necesarias |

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