# Ficha de patrón del agente · Asistente de Desarrollo Atlántica

> Sesión 7. Una página. Justificad cada decisión: la respuesta por defecto es «la solución más simple que funcione».

## 1. Objetivo en una frase

<El asistente ayuda al equipo de Desarrollo de Atlántica a resolver dudas técnicas, validar código y generar pruebas unitarias para asegurar el cumplimiento de la arquitectura y guía de estilo.>

## 2. Patrón elegido

| Opción | ¿Sirve? | Motivo |
| --- | --- | --- |
| Prompt único | No | No permite interactuar con el repositorio ni ejecutar pruebas. |
| Workflow fijo (pasos en código) | No | Las consultas del usuario son impredecibles y requieren razonamiento. |
| Enrutador (clasifica y deriva) | No | No es necesario separar tareas, el modelo puede decidir qué herramienta usar. |
| Agente con herramientas (ReAct) | Sí | Permite razonar sobre qué herramienta usar (leer código, buscar doc, ejecutar pruebas) para resolver la duda. |
| Planificar-ejecutar | No | La complejidad de las tareas es baja para requerir un planificador previo. |
| Multiagente | No | Un solo agente con acceso a las herramientas es suficiente para este reto. |

**Patrón elegido:** Agente con herramientas (ReAct) **porque** permite al modelo decidir dinámicamente si necesita consultar la documentación, leer un fichero específico, comprobar el estilo o ejecutar pruebas para responder con precisión. **No elegimos uno más simple porque** un prompt único no tiene acceso a las herramientas de ejecución y lectura del repositorio.

## 3. Herramientas previstas

| Herramienta | Qué hace | Solo lectura / con efectos | Sistema del cliente |
| --- | --- | --- | --- |
| `buscar_documentacion` | Busca en el índice RAG | Solo lectura | Documentación de Atlántica |
| `listar_ficheros` | Lista archivos Python | Solo lectura | Repositorio de Atlántica |
| `leer_fichero` | Lee contenido de un archivo | Solo lectura | Repositorio de Atlántica |
| `comprobar_estilo` | Valida código contra guía | Solo lectura | Guía de estilo |
| `ejecutar_pruebas` | Ejecuta pytest en entorno aislado | Solo lectura | Entorno de pruebas |
| `calcular` | Realiza operaciones aritméticas | Solo lectura | Calculadora interna |
| `calcular_tarifa` | Calcula precio con código actual | Solo lectura | Sistema de tarifas |

## 4. Bucle

- Máximo de pasos: 6
- Termina cuando: el modelo responde sin pedir herramientas / se alcanza el máximo / se detecta un bucle
- Si una herramienta falla: el error vuelve al modelo como texto; tras 2 fallos responde con lo que tiene y lo indica

## 5. Puntos de intervención humana

| Momento | Qué decide la persona | Cómo se presenta |
| --- | --- | --- |
| Validación de propuesta | El usuario confirma si la solución o el código propuesto es correcto. | El agente presenta la respuesta final y pregunta si requiere ajustes. |

## 6. Diagrama

```mermaid
flowchart LR
    U[Usuario] --> A[Agente ReAct]
    A -->|Consulta| R[(Índice RAG / Repositorio)]
    A -->|Acción| H{¿Ejecutar pruebas?}
    H -->|Sí| T[Ejecutar Pruebas / Calcular]
    T --> A
    A --> U
```