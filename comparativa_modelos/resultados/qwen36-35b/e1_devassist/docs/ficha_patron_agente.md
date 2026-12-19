# Ficha de patrón del agente · Asistente para el equipo de Desarrollo de Atlántica

> Sesión 7. Una página. Justificad cada decisión: la respuesta por defecto es «la solución más simple que funcione».

## 1. Objetivo en una frase

El asistente ayuda al equipo de desarrollo de Atlántica Logística a validar código, resolver dudas de arquitectura y generar pruebas unitarias para conseguir entregas de software consistentes con la guía de estilo y funcionales.

## 2. Patrón elegido

| Opción | ¿Sirve? | Motivo |
| --- | --- | --- |
| Prompt único | No | Requiere múltiples pasos (leer docs, revisar código, ejecutar pruebas) que un prompt único no maneja bien. |
| Workflow fijo (pasos en código) | No | Las tareas son heterogéneas (búsqueda, revisión, cálculo) que no siguen un flujo lineal único. |
| Enrutador (clasifica y deriva) | No | La complejidad de las herramientas y el contexto hacen que la clasificación previa añada latencia sin beneficio claro. |
| Agente con herramientas (ReAct) | Sí | Permite al modelo decidir dinámicamente qué herramienta usar según la consulta del usuario (ej. leer docs vs ejecutar pruebas). |
| Planificar-ejecutar | No | El overhead de planificación es innecesario para tareas de validación y consulta directa. |
| Multiagente | No | La complejidad no justifica la coordinación entre múltiples agentes para este alcance. |

**Patrón elegido:** Agente con herramientas (ReAct) **porque** permite al modelo seleccionar dinámicamente la herramienta adecuada (buscar_documentacion, comprobar_estilo, ejecutar_pruebas, etc.) según la intención del usuario, manteniendo la simplicidad de un solo agente. **No elegimos uno más simple porque** un prompt único no puede ejecutar código ni leer archivos del repositorio, y un workflow fijo no se adapta a la variedad de tareas (consulta vs validación vs cálculo).

## 3. Herramientas previstas

| Herramienta | Qué hace | Solo lectura / con efectos | Sistema del cliente |
| --- | --- | --- | --- |
| `buscar_documentacion` | Busca en la documentación interna de Atlántica Logística | Solo lectura | Documentación de Atlántica |
| `leer_fichero` | Lee ficheros Python del repositorio | Solo lectura | Repositorio de código |
| `listar_ficheros` | Lista los ficheros Python del repositorio | Solo lectura | Repositorio de código |
| `comprobar_estilo` | Valida código contra la guía de estilo | Solo lectura | Guía de estilo |
| `ejecutar_pruebas` | Ejecuta pruebas unitarias en directorio aislado | Solo lectura | Entorno de pruebas aislado |
| `calcular` | Realiza operaciones aritméticas | Solo lectura | Motor de cálculo |
| `calcular_tarifa` | Calcula precio de envío con lógica actual | Solo lectura | Módulo de tarifas |

## 4. Bucle

- Máximo de pasos: 6
- Termina cuando: el modelo responde con la información solicitada sin necesidad de más herramientas / se alcanza el máximo de pasos / se detecta un bucle infinito
- Si una herramienta falla: el error vuelve al modelo como texto; tras 2 fallos consecutivos del mismo tipo, el agente responde con lo que tiene y indica el error.

## 5. Puntos de intervención humana

| Momento | Qué decide la persona | Cómo se presenta |
| --- | --- | --- |
| Validación de código crítico | Aprobación de cambios en lógica de negocio antes de su uso | Mensaje del agente solicitando confirmación explícita |
| Resultados de pruebas fallidas | Decisión sobre si ignorar fallos o corregir código | Informe de pruebas con opciones de acción |
| Consultas ambiguas | Aclaración de requisitos no especificados | Pregunta directa del agente al usuario |

## 6. Diagrama

```mermaid
flowchart LR
    U[Usuario] --> A[Agente ReAct]
    A -->|consulta docs| R[(Índice RAG)]
    A -->|lee código| Repo[(Repositorio)]
    A -->|valida estilo| Est[(Guía de Estilo)]
    A -->|ejecuta pruebas| Test[(Entorno Aislado)]
    A -->|calcula tarifas| Calc[(Módulo Tarifas)]
    R --> A
    Repo --> A
    Est --> A
    Test --> A
    Calc --> A
    A -->|responde| U
```