

<<<<<< p7_ficha-A >>>>>>
# Ficha de patrón del agente · <reto>

> Sesión 7. Una página. Justificad cada decisión: la respuesta por defecto es «la solución más simple que funcione».

## 1. Objetivo en una frase

El asistente ayuda a los desarrolladores de Atlántica Logística a revisar código, comprobar estilo, ejecutar pruebas y calcular tarifas para conseguir una mayor calidad y consistencia en el desarrollo.

## 2. Patrón elegido

| Opción | ¿Sirve? | Motivo |
| --- | --- | --- |
| Prompt único | No | No permite manejar múltiples tareas ni integrar herramientas |
| Workflow fijo (pasos en código) | No | No es flexible para diferentes consultas |
| Enrutador (clasifica y deriva) | No | No se requiere clasificación compleja |
| Agente con herramientas (ReAct) | Sí | Permite integrar herramientas y manejar múltiples tareas |
| Planificar-ejecutar | No | No se requiere planificación detallada |
| Multiagente | No | No se necesita coordinación entre agentes |

**Patrón elegido:** Agente con herramientas (ReAct) **porque** permite integrar herramientas y manejar múltiples tareas. **No elegimos uno más simple porque** la complejidad de las tareas requiere un enfoque estructurado y flexible.

## 3. Herramientas previstas

| Herramienta | Qué hace | Solo lectura / con efectos | Sistema del cliente |
| --- | --- | --- | --- |
| `buscar_documentacion` | Busca en el índice RAG | Solo lectura | Documentación de Atlántica |
| `comprobar_estilo` | Comprueba código contra la guía de estilo | Solo lectura | Código de Atlántica |
| `ejecutar_pruebas` | Ejecuta pruebas unitarias | Solo lectura | Repositorio de Atlántica |
| `calcular_tarifa` | Calcula tarifas de envío | Solo lectura | Sistema de cálculo de Atlántica |

## 4. Bucle

- Máximo de pasos: 6
- Termina cuando: el modelo responde sin pedir herramientas / se alcanza el máximo / se detecta un bucle
- Si una herramienta falla: el error vuelve al modelo como texto; tras 2 fallos responde con lo que tiene y lo indica

## 5. Puntos de intervención humana

| Momento | Qué decide la persona | Cómo se presenta |
| --- | --- | --- |
| Confirmación de la acción | ¿Ejecutar la herramienta? | Respuesta binaria: sí / no |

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

<<<<<< p7_ficha-B >>>>>>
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

<<<<<< p7_ficha-C >>>>>>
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

<<<<<< p7_ficha-D >>>>>>
# Ficha de patrón del agente · R1 · DevAssist de Atlántica Logística

> Sesión 7. Una página. Justificad cada decisión: la respuesta por defecto es «la solución más simple que funcione».

## 1. Objetivo en una frase

El asistente ayuda al equipo de Desarrollo de Atlántica Logística a resolver dudas sobre la guía de estilo y la arquitectura de referencia, revisar código y proponer pruebas unitarias, con resultados verificables mediante los fragmentos citados, las comprobaciones realizadas y el resultado de pytest cuando se ejecute.

## 2. Patrón elegido

| Opción | ¿Sirve? | Motivo |
| --- | --- | --- |
| Prompt único | No | Por sí solo no puede consultar documentación ni verificar código o pruebas. |
| Workflow fijo (pasos en código) | Sí | Permite definir una secuencia por tarea, con ramas para gestionar la evidencia y los errores. |
| Enrutador (clasifica y deriva) | Sí | Puede dirigir cada petición a su flujo, aunque una petición puede combinar varias tareas. |
| Agente con herramientas (ReAct) | Sí | Elige la siguiente consulta o comprobación según la petición y los resultados obtenidos. |
| Planificar-ejecutar | Sí | Permite preparar un plan, aunque estas tareas se pueden resolver decidiendo un paso cada vez. |
| Multiagente | Sí | Permite repartir documentación, revisión y pruebas, con un coste adicional de coordinación. |

**Patrón elegido:** agente con herramientas (ReAct) **porque** un solo asistente puede reunir y verificar la información que requiere cada petición. **No elegimos uno más simple porque** las comprobaciones necesarias pueden depender de lo que devuelva una consulta o del resultado de una prueba.

## 3. Herramientas previstas

| Herramienta | Qué hace | Solo lectura / con efectos | Sistema del cliente |
| --- | --- | --- | --- |
| `buscar_documentacion` | Recupera fragmentos numerados sobre la guía y la arquitectura. | Solo lectura | Documentación de Atlántica |
| `calcular` | Resuelve toda operación aritmética que requiera la respuesta. | Solo lectura | Calculadora |
| `listar_ficheros` | Localiza los ficheros Python disponibles. | Solo lectura | Repositorio Python |
| `leer_fichero` | Consulta el código del fichero indicado. | Solo lectura | Repositorio Python |
| `comprobar_estilo` | Contrasta código Python con la guía de estilo. | Solo lectura | Comprobador de estilo |
| `ejecutar_pruebas` | Ejecuta pytest en una copia aislada con `from tarifas.calculo import calc`. | Solo lectura | Copia aislada del repositorio |
| `calcular_tarifa` | Obtiene el precio de un envío con el código vigente. | Solo lectura | Módulo de tarifas |

## 4. Bucle

- **Máximo de pasos.** Seis llamadas a herramientas por petición, para acotar la ejecución.
- **Termina cuando** el modelo responde sin pedir otra herramienta, alcanza el máximo o detecta que repite una llamada sin obtener información nueva.
- **Si una herramienta falla**, el error vuelve al modelo como texto para que pueda corregir la llamada. Tras dos fallos, el asistente responde con la evidencia disponible e indica qué quedó sin verificar.

## 5. Puntos de intervención humana

| Momento | Qué decide la persona | Cómo se presenta |
| --- | --- | --- |
| Falta un dato imprescindible para continuar. | Qué fichero, fragmento o dato de entrada debe usar el asistente. | Una pregunta concreta que identifica el dato necesario. |
| La revisión propone cambios o pruebas. | Qué cambios aplicar y qué pruebas incorporar al repositorio. | Hallazgos con su evidencia y pruebas propuestas con el resultado de pytest si se ejecutaron. |

## 6. Diagrama

```mermaid
flowchart LR
    U[Usuario] --> A[Agente]
    A -->|consulta o comprueba| T[Herramientas de solo lectura]
    T -->|resultado o error| A
    A -->|pide un dato imprescindible| U
    A -->|responde con la evidencia disponible| U
```

<<<<<< p7_ficha-E >>>>>>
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

<<<<<< p7_ficha-F >>>>>>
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

<<<<<< p7_ficha-G >>>>>>
Voy a revisar el material del repositorio para fundamentar la ficha.

<<<<<< p7_ficha-H >>>>>>
# Ficha de patrón del agente · R1 · DevAssist

## 1. Objetivo en una frase

El asistente ayuda a desarrolladores de Atlántica Logística a revisar código, aplicar guías de estilo, proponer pruebas unitarias y calcular tarifas de envío, para conseguir un desarrollo coherente y sin errores.

## 2. Patrón elegido

| Opción | ¿Sirve? | Motivo |
| --- | --- | --- |
| Prompt único | No | No permite interacción dinámica ni múltiples pasos. |
| Workflow fijo (pasos en código) | No | No permite adaptación a consultas variables ni uso de herramientas. |
| Enrutador (clasifica y deriva) | No | No soporta interacción compleja ni múltiples herramientas. |
| Agente con herramientas (ReAct) | Sí | Permite al modelo decidir qué herramientas usar y en qué orden. |
| Planificar-ejecutar | No | No es necesario para este tipo de tareas de asistencia. |
| Multiagente | No | No se requiere coordinación entre agentes para este reto. |

**Patrón elegido:** *Agente con herramientas (ReAct)* **porque** permite al modelo interactuar con múltiples herramientas de forma autónoma, adaptándose a las necesidades del usuario. **No elegimos uno más simple porque** necesitamos soportar múltiples tipos de consultas y acciones, como revisión de código, cálculo de tarifas y búsqueda de documentación.

## 3. Herramientas previstas

| Herramienta | Qué hace | Solo lectura / con efectos | Sistema del cliente |
| --- | --- | --- | --- |
| `buscar_documentacion` | Busca en el índice RAG | Solo lectura | Documentación de Atlántica |
| `calcular` | Calcula expresiones aritméticas | Solo lectura | Sistema interno |
| `listar_ficheros` | Lista los ficheros Python del repositorio | Solo lectura | Repositorio |
| `leer_fichero` | Lee un fichero del repositorio | Solo lectura | Repositorio |
| `comprobar_estilo` | Revisa código Python contra guía de estilo | Solo lectura | Repositorio |
| `ejecutar_pruebas` | Ejecuta pruebas unitarias en un entorno aislado | Solo lectura | Repositorio |
| `calcular_tarifa` | Calcula el precio de un envío | Solo lectura | Código actual |

## 4. Bucle

- Máximo de pasos: **6**
- Termina cuando: **el modelo responde sin pedir herramientas / se alcanza el máximo / se detecta un bucle**
- Si una herramienta falla: **el error vuelve al modelo como texto; tras 2 fallos responde con lo que tiene y lo indica**

## 5. Puntos de intervención humana

| Momento | Qué decide la persona | Cómo se presenta |
| --- | --- | --- |
| Al ejecutar pruebas | Confirmar si se desea ejecutar las pruebas propuestas | Pregunta al modelo si desea continuar |
| Al proponer cambios de estilo | Aceptar o rechazar sugerencias de estilo | Mensaje de confirmación del modelo |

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