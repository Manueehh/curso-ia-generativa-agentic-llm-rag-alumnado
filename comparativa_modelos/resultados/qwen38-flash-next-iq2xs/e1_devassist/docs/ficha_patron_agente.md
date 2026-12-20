# Ficha de patrón del agente · Asistente de Desarrollo Atlántica

> Sesión 7. Una página. Justificad cada decisión: la respuesta por defecto es «la solución más simple que funcione».

## 1. Objetivo en una frase

El asistente ayuda al equipo de Desarrollo de Atlántica a revisar código, consultar normas y validar cálculos para conseguir entregas de software alineadas con la arquitectura de referencia y la guía de estilo sin intervención manual constante.

## 2. Patrón elegido

| Opción | ¿Sirve? | Motivo |
| --- | --- | --- |
| Prompt único | No | No puede acceder a ficheros, ejecutar pruebas ni consultar la base de conocimiento en tiempo real. |
| Workflow fijo (pasos en código) | No | Las consultas son variadas (estilo, lógica, pruebas, tarifas); un flujo rígido no cubre la diversidad de peticiones. |
| Enrutador (clasifica y deriva) | No | Añade complejidad innecesaria; el modelo puede decidir qué herramienta usar en cada paso. |
| Agente con herramientas (ReAct) | Sí | Permite razonar sobre la petición, seleccionar la herramienta adecuada (lectura, cálculo, estilo) y actuar iterativamente. |
| Planificar-ejecutar | No | Las tareas son atómicas o de complejidad baja/media; no requieren una planificación previa extensa. |
| Multiagente | No | Un solo agente con acceso a todas las herramientas es suficiente y reduce latencia y coste. |

**Patrón elegido:** Agente con herramientas (ReAct) **porque** el usuario necesita combinar consultas de documentación, lectura de código, verificación de estilo y ejecución de pruebas en un mismo flujo conversacional. **No elegimos uno más simple porque** un prompt único carece de acceso a los datos dinámicos del repositorio y a la lógica de negocio actualizada.

## 3. Herramientas previstas

| Herramienta | Qué hace | Solo lectura / con efectos | Sistema del cliente |
| --- | --- | --- | --- |
| `buscar_documentacion` | Busca en el índice RAG | Solo lectura | Documentación de Atlántica |
| `listar_ficheros` | Lista los ficheros Python del repositorio | Solo lectura | Repositorio Git |
| `leer_fichero` | Lee el contenido de un fichero específico | Solo lectura | Repositorio Git |
| `comprobar_estilo` | Analiza código contra la guía de estilo | Solo lectura | Motor de linting interno |
| `ejecutar_pruebas` | Ejecuta pytest en entorno aislado | Solo lectura (entorno sandbox) | Entorno de pruebas CI |
| `calcular_tarifa` | Calcula precio de envío con lógica actual | Solo lectura (lógica de negocio) | Módulo `tarifas.calculo` |
| `calcular` | Realiza operaciones aritméticas simples | Solo lectura | Calculadora interna |

## 4. Bucle

- Máximo de pasos: 6
- Termina cuando: el modelo genera una respuesta final sin solicitar más herramientas, se alcanza el límite de pasos o se detecta una repetición de acciones.
- Si una herramienta falla: el error se devuelve al modelo como texto para que intente una alternativa o explique la limitación; tras 2 fallos consecutivos, el agente responde con la información disponible y advierte de la incompletitud.

## 5. Puntos de intervención humana

| Momento | Qué decide la persona | Cómo se presenta |
| --- | --- | --- |
| Antes de ejecutar pruebas | Si el código propuesto es seguro para su ejecución en el sandbox | El agente muestra el código de prueba generado y pide confirmación explícita. |
| Ante ambigüedad en la norma | Si la interpretación de la guía de estilo es correcta para el caso concreto | El agente cita la norma encontrada y pregunta si aplica al contexto actual. |
| Si la herramienta falla repetidamente | Si se debe escalar a un desarrollador senior o intentar otra vía | El agente resume el problema y sugiere opciones de acción. |

## 6. Diagrama

```mermaid
flowchart LR
    U[Usuario] --> A[Agente]
    A -->|consulta| R[(Índice RAG)]
    A -->|lee código| F[(Repositorio)]
    A -->|analiza estilo| S[Motor Lint]
    A -->|ejecuta tests| T[Entorno Sandbox]
    A -->|calcula tarifa| C[Módulo Tarifas]
    A -->|propone acción| H{¿Confirma la persona?}
    H -->|sí| T
    H -->|no| A
    A --> U
```