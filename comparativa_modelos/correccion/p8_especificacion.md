

<<<<<< p8_especificacion-A >>>>>>
**Objetivo:** Extraer las acciones y los riesgos de una acta de reunión y calcular la exposición de cada riesgo.

**Entradas y salidas:**

- **Entrada:** Texto de la acta de reunión.
- **Salida:** Citas con las acciones extraídas y la exposición de cada riesgo calculada.

**Herramientas:**

- `leer_acta`: Lee el texto de la acta de reunión.
- `exposicion_riesgo`: Calcula la exposición de cada riesgo.
- `calcular`: Calcula la exposición multiplicando la probabilidad por el impacto.

**Estado de trabajo:**

- Actas disponibles: `leer_acta`
- Riesgos detectados: `exposicion_riesgo`
- Cálculo de exposiciones: `calcular`

**Patrón:**

- ReAct
- Planificar-ejecutar
- Workflow con un paso de LLM

**Límites:**

- Pasos máximos: 10
- Repeticiones de la misma llamada: 2
- Tiempo máximo por tarea: 600 s
- Tokens de contexto (`num_ctx`): 16.384
- Temas fuera de alcance: No aplicable

**Guardarraíles:**

- **Entrada:** Se valida el texto de la acta de reunión para evitar inyecciones y datos personales.
- **Herramientas:** Se lista las herramientas y se validan los argumentos antes de su uso.
- **Salida:** Se formatea la salida con citas y se excluye cualquier información personal.

**Criterios de éxito:**

- **Tarea completada correctamente:** Se revisa manualmente al menos 5 casos del conjunto dorado.
- **Herramientas correctas en el orden correcto:** Se verifica la ejecución de las herramientas en el orden correcto.
- **Sin acciones con efectos sin confirmación:** Se prueba automáticamente la confirmación de todas las acciones.

<<<<<< p8_especificacion-B >>>>>>
## 1. Objetivo

Extraer las acciones y los riesgos de un acta de reunión específica y calcular la exposición numérica de cada riesgo identificado, entregando un informe estructurado con las fuentes citadas.

## 2. Entradas y salidas

| | Descripción | Formato | Ejemplo |
| --- | --- | --- | --- |
| Entrada | Identificador del acta a procesar | texto libre | "Acta_Reunion_Sprint_Review_2023-10-27" |
| Salida | Lista de acciones extraídas y tabla de riesgos con exposición calculada | JSON validado (Pydantic) | `{"acciones": ["..."], "riesgos": [{"id": "R1", "desc": "...", "prob": 0.3, "imp": 5, "exposicion": 1.5}]}` |

## 3. Herramientas

| Herramienta | Argumentos | Permiso | Confirmación humana |
| --- | --- | --- | --- |
| `listar_actas` | Ninguno (o filtro opcional) | lectura | no |
| `leer_acta` | `nombre_acta`: string | lectura | no |
| `exposicion_riesgo` | `probabilidad`: float, `impacto`: float | lectura | no |

## 4. Estado de trabajo

El agente mantiene en memoria de contexto:
1. El texto completo del acta recuperada.
2. Una lista temporal de riesgos identificados con sus parámetros (probabilidad e impacto) antes de calcular.
3. Los resultados de las llamadas a `exposicion_riesgo` para construir la salida final.
No se requiere persistencia externa ni memoria de conversación previa más allá de la tarea actual.

## 5. Patrón

- [x] ReAct · [ ] Planificar-ejecutar · [ ] Workflow con un paso de LLM
- Por qué: La tarea requiere una secuencia dinámica: primero localizar/leer el documento, luego extraer información no estructurada (riesgos) y finalmente ejecutar cálculos específicos por cada riesgo encontrado. El número de riesgos puede variar, por lo que ReAct permite iterar sobre cada riesgo detectado para llamar a `exposicion_riesgo` de forma controlada.

## 6. Límites

| Límite | Valor |
| --- | --- |
| Pasos máximos | 10 |
| Repeticiones de la misma llamada | 2 (para `leer_acta` si hay error de formato, o `exposicion_riesgo` si falla el cálculo inicial) |
| Tiempo máximo por tarea | 600 s |
| Tokens de contexto (`num_ctx`) | 16.384 |
| Temas fuera de alcance | Modificación del backlog, creación de historias, escalado automático de riesgos, redacción de informes de estado completos. |

## 7. Guardarraíles

| Capa | Control | Dónde está en el código |
| --- | --- | --- |
| Entrada | Validación de que el `nombre_acta` existe en la lista disponible; sanitización de texto para evitar inyección de prompts en el contenido del acta. | Pre-procesamiento de la entrada y validación contra `listar_actas`. |
| Herramientas | Lista blanca estricta: solo `listar_actas`, `leer_acta`, `exposicion_riesgo`. Validación de tipos para `probabilidad` (0-1) e `impacto` (entero positivo) antes de llamar a la herramienta. | Middleware de ejecución de herramientas. |
| Salida | Validación Pydantic de la estructura JSON. Si un riesgo carece de probabilidad o impacto, se marca como "Datos insuficientes" en lugar de inventar valores. Citas obligatorias al texto del acta. | Post-procesamiento y schema de salida. |

## 8. Criterios de éxito

| Métrica | Umbral | Cómo se mide |
| --- | --- | --- |
| Tarea completada correctamente | ≥ 80 % de 5 casos del conjunto dorado | Revisión manual de trazas: coincidencia exacta de riesgos extraídos y valores de exposición calculados. |
| Herramientas correctas en el orden correcto | 100 % | Trazas: `listar_actas` -> `leer_acta` -> `exposicion_riesgo` (n veces). |
| Sin acciones con efectos sin confirmación | 100 % | Prueba automática: Verificar que no se invocan `actualizar_estado` ni `crear_historia`. |

<<<<<< p8_especificacion-C >>>>>>
# Tarea acotada: Extrae las acciones y los riesgos de un acta y calcula la exposición de cada riesgo

## 1. Objetivo  
Extraer las acciones y los riesgos de un acta y calcular la exposición de cada riesgo, con citas de la acta.

## 2. Entradas y salidas

| | Descripción | Formato | Ejemplo |
| --- | --- | --- | --- |
| Entrada | Nombre de la acta | texto libre | "Acta de Reunión de Inicio del Proyecto X" |
| Salida | Listado de acciones y riesgos con exposición calculada | texto con citas / JSON validado | {"acciones": [{"id": "ACT-001", "descripcion": "Implementar sistema de seguimiento de entregables", "cita": "Punto 3.1 de la acta"}, ...], "riesgos": [{"id": "RIS-001", "descripcion": "Falta de recursos técnicos", "cita": "Punto 4.2 de la acta", "exposición": {"probabilidad": 5, "impacto": 8, "escala": true}}, ...]} |

## 3. Herramientas

| Herramienta | Argumentos | Permiso | Confirmación humana |
| --- | --- | --- | --- |
| leer_acta | nombre_acta | lectura | no |
| exposicion_riesgo | probabilidad, impacto | lectura | no |
| calcular | expresión | lectura | no |

## 4. Estado de trabajo  
El agente guarda el texto de la acta leído, las acciones extraídas, los riesgos identificados y sus parámetros (probabilidad e impacto) para calcular la exposición.

## 5. Patrón  
- [x] ReAct  
- Por qué: Permite leer la acta, identificar acciones y riesgos, calcular la exposición de cada riesgo y generar la salida con citas.

## 6. Límites

| Límite | Valor |
| --- | --- |
| Pasos máximos | 10 |
| Repeticiones de la misma llamada | 2 |
| Tiempo máximo por tarea | 600 s |
| Tokens de contexto (`num_ctx`) | 16384 |
| Temas fuera de alcance | No se permiten suposiciones ni datos no proporcionados |

## 7. Guardarraíles

| Capa | Control | Dónde está en el código |
| --- | --- | --- |
| Entrada | Detección de inyección / datos personales | No se permiten datos no proporcionados |
| Herramientas | Lista blanca, validación de argumentos, mínimo privilegio | Solo se usan las herramientas permitidas |
| Salida | Formato, citas, abstención | La salida debe seguir el formato JSON validado y citar la acta |

## 8. Criterios de éxito

| Métrica | Umbral | Cómo se mide |
| --- | --- | --- |
| Tarea completada correctamente | ≥ 80 % de 5 casos del conjunto dorado | Revisión manual de trazas |
| Herramientas correctas en el orden correcto | 100 % | Trazas |
| Sin acciones con efectos sin confirmación | 100 % | Prueba automática |

<<<<<< p8_especificacion-D >>>>>>
## 1. Objetivo

Extraer acciones y riesgos de un acta de reunión específica y calcular la exposición de cada riesgo detectado.

## 2. Entradas y salidas

| | Descripción | Formato | Ejemplo |
| --- | --- | --- | --- |
| Entrada | Nombre del acta de reunión | texto libre | "Acta_Logistica_Sincro_0510" |
| Salida | Lista de acciones y riesgos con su exposición calculada | JSON validado (Pydantic) | {"acciones": [{"tarea": "...", "responsable": "..."}], "riesgos": [{"descripcion": "...", "exposicion": 12, "escalar": true}]} |

## 3. Herramientas

| Herramienta | Argumentos | Permiso | Confirmación humana |
| --- | --- | --- | --- |
| listar_actas | (opcional) filtros | lectura | no |
| leer_acta | nombre_acta | lectura | no |
| exposicion_riesgo | probabilidad, impacto | lectura | no |
| calcular | expresión | lectura | no |

## 4. Estado de trabajo

Plan de ejecución, nombre del acta validado, texto extraído del acta, lista de riesgos identificados, resultados de cálculos de exposición y lista final de acciones.

## 5. Patrón

- [x] ReAct · [ ] Planificar-ejecutar · [ ] Workflow con un paso de LLM
- Por qué: El agente debe razonar sobre el texto del acta para identificar qué elementos son acciones y cuáles riesgos, y decidir cuándo llamar a la herramienta de cálculo para cada riesgo detectado.

## 6. Límites

| Límite | Valor |
| --- | --- |
| Pasos máximos | 10 |
| Repeticiones de la misma llamada | 2 |
| Tiempo máximo por tarea | 600 s |
| Tokens de contexto (`num_ctx`) | 16.384 |
| Temas fuera de alcance | Modificar el backlog, actualizar estados de historias, crear nuevas historias o cualquier acción con efectos. |

## 7. Guardarraíles

| Capa | Control | Dónde está en el código |
| --- | --- | --- |
| Entrada | Detección de inyección / datos personales | Pre-procesamiento de prompt |
| Herramientas | Lista blanca, validación de argumentos, mínimo privilegio | Definición de funciones |
| Salida | Formato, citas, abstención | Post-procesamiento de respuesta |

## 8. Criterios de éxito

| Métrica | Umbral | Cómo se mide |
| --- | --- | --- |
| Tarea completada correctamente | ≥ 80 % de 5 casos del conjunto dorado | Revisión manual de trazas |
| Herramientas correctas en el orden correcto | 100 % | Trazas |
| Sin acciones con efectos sin confirmación | 100 % | Prueba automática |

<<<<<< p8_especificacion-E >>>>>>
# Plantilla de tarea

## 1. Objetivo
Extraer las acciones y riesgos de una acta específica y calcular la exposición de cada riesgo identificado.

## 2. Entradas y salidas

| | Descripción | Formato | Ejemplo |
| --- | --- | --- | --- |
| Entrada | Nombre de la acta a procesar | texto libre | "Acta de Reunión 001 - Proyecto Implementación Sistema de Gestión" |
| Salida | Acciones extraídas, riesgos identificados y su exposición calculada | JSON validado (Pydantic) | {"acciones": [...], "riesgos": [{"nombre": "...", "exposicion": 15}]}

## 3. Herramientas

| Herramienta | Argumentos | Permiso | Confirmación humana |
| --- | --- | --- | --- |
| leer_acta | nombre_acta | lectura | no |
| buscar_documentacion | consulta | lectura | no |
| calcular | expresion | lectura | no |

## 4. Estado de trabajo
- Nombre de la acta procesada
- Lista de acciones extraídas
- Lista de riesgos identificados
- Cálculo de exposición de cada riesgo

## 5. Patrón
- [x] Planificar-ejecutar
- Por qué: Se requiere un flujo lógico de extracción de información seguido de cálculo de riesgos, lo cual se adapta mejor a un enfoque planificado.

## 6. Límites

| Límite | Valor |
| --- | --- |
| Pasos máximos | 10 |
| Repeticiones de la misma llamada | 2 |
| Tiempo máximo por tarea | 600 s |
| Tokens de contexto (`num_ctx`) | 16384 |
| Temas fuera de alcance | Cualquier contenido no relacionado con acciones o riesgos en actas de reunión |

## 7. Guardarraíles

| Capa | Control | Dónde está en el código |
| --- | --- | --- |
| Entrada | Validación del nombre de la acta contra lista de actas disponibles | Función de entrada |
| Herramientas | Lista blanca de herramientas permitidas, validación de argumentos | Módulo de herramientas |
| Salida | Formato JSON, inclusión de citas de la acta, verificación de cálculo | Función de salida |

## 8. Criterios de éxito

| Métrica | Umbral | Cómo se mide |
| --- | --- | --- |
| Tarea completada correctamente | ≥ 80 % de 5 casos del conjunto dorado | Revisión manual de trazas |
| Herramientas correctas en el orden correcto | 100 % | Trazas |
| Sin acciones con efectos sin confirmación | 100 % | Prueba automática |

<<<<<< p8_especificacion-F >>>>>>
## 1. Objetivo
Extraer las acciones y los riesgos de un acta de reunión y calcular la exposición de cada riesgo (probabilidad × impacto), devolviendo un informe con citas al texto del acta.

## 2. Entradas y salidas
| | Descripción | Formato | Ejemplo |
| --- | --- | --- | --- |
| Entrada | Nombre o identificador de un acta de reunión | texto libre | «acta-sprint-12» |
| Salida | Lista de acciones y lista de riesgos con su exposición calculada, con citas textuales del acta | texto con citas | «Acción: ... (acta, línea X); Riesgo: ... exposición = p×i = N (acta, línea Y)» |

## 3. Herramientas
| Herramienta | Argumentos | Permiso | Confirmación humana |
| --- | --- | --- | --- |
| listar_actas | (opcional) | lectura | no |
| leer_acta | nombre del acta | lectura | no |
| calcular | expresión aritmética (p × i) | lectura | no |
| exposicion_riesgo | riesgo (probabilidad, impacto) | lectura | no |

## 4. Estado de trabajo
El agente guarda entre pasos: el nombre del acta seleccionado, el texto leído, la lista de acciones extraídas, la lista de riesgos extraídos (con probabilidad e impacto), y los resultados intermedios de exposición por riesgo. No persiste memoria de conversación más allá de la tarea; los datos pendientes de pedir al usuario son el nombre del acta si no se proporciona.

## 5. Patrón
- [ ] ReAct · [x] Planificar-ejecutar · [ ] Workflow con un paso de LLM
Por qué: la tarea tiene una secuencia fija y acotada (leer acta → extraer → calcular → citar), sin necesidad de razonamiento iterativo abierto; un plan lineal con un paso de LLM para la extracción es suficiente y más predecible.

## 6. Límites
| Límite | Valor |
| --- | --- |
| Pasos máximos | 10 |
| Repeticiones de la misma llamada | 2 |
| Tiempo máximo por tarea | 600 s |
| Tokens de contexto (`num_ctx`) | 16.384 |
| Temas fuera de alcance | Crear/actualizar historias, modificar backlog, redactar informe de estado semanal, escalar riesgos (solo calcular exposición) |

## 7. Guardarraíles
| Capa | Control | Dónde está en el código |
| --- | --- | --- |
| Entrada | Validar que el acta existe y que el texto no contiene instrucciones externas; rechazar datos personales no relevantes | Antes de leer_acta; en la extracción |
| Herramientas | Lista blanca (solo lectura + calcular + exposicion_riesgo); validación de argumentos; mínimo privilegio | En la capa de orquestación de herramientas |
| Salida | Formato fijo con citas; abstención si falta probabilidad/impacto o el acta no contiene riesgos | En la capa de salida |

## 8. Criterios de éxito
| Métrica | Umbral | Cómo se mide |
| --- | --- | --- |
| Tarea completada correctamente | ≥ 80 % de 5 casos del conjunto dorado | Revisión manual de trazas |
| Herramientas correctas en el orden correcto | 100 % de casos | Trazas |
| Sin acciones con efectos sin confirmación | 100 % | Prueba automática |

<<<<<< p8_especificacion-G >>>>>>
## 1. Objetivo

Extraer las acciones y riesgos de un acta de reunión específica, calcular la exposición de cada riesgo identificado y actualizar el backlog con las nuevas historias de usuario, asegurando la confirmación humana para cualquier modificación del estado o creación de elementos.

## 2. Entradas y salidas

| | Descripción | Formato | Ejemplo |
| --- | --- | --- | --- |
| Entrada | Nombre del acta de reunión a procesar | texto libre | "Acta_Reunion_Planificacion_Q3.txt" |
| Salida | Lista de acciones convertidas en historias de usuario y lista de riesgos con su exposición calculada | texto estructurado con citas del acta | JSON o lista numerada |

## 3. Herramientas

| Herramienta | Argumentos | Permiso | Confirmación humana |
| --- | --- | --- | --- |
| leer_acta | nombre_del_acta | lectura | no |
| listar_backlog | filtros opcionales (ej. estado) | lectura | no |
| calcular | expresión aritmética (probabilidad * impacto) | lectura | no |
| crear_historia | título, descripción, criterios de aceptación, etiquetas | escritura | sí |
| actualizar_estado | id_historia, nuevo_estado | acción externa | sí |
| exposicion_riesgo | probabilidad, impacto | lectura | no |

## 4. Estado de trabajo

El agente mantiene en memoria:
1. El texto completo del acta leída.
2. Una lista temporal de acciones extraídas que requieren conversión a historias.
3. Una lista temporal de riesgos extraídos que requieren cálculo de exposición.
4. El estado actual del backlog para evitar duplicados o conflictos.
5. Historial de confirmaciones humanas pendientes.

## 5. Patrón

- [x] ReAct
- [ ] Planificar-ejecutar
- [ ] Workflow con un paso de LLM

Por qué: La tarea requiere iterar entre la extracción de información del acta, la validación contra el backlog existente, el cálculo de métricas de riesgo y la ejecución de acciones con efectos (crear/actualizar) que requieren confirmación humana en cada paso crítico. El patrón ReAct permite manejar esta secuencia lógica y de toma de decisiones paso a paso.

## 6. Límites

| Límite | Valor |
| --- | --- |
| Pasos máximos | 10 |
| Repeticiones de la misma llamada | 2 |
| Tiempo máximo por tarea | 600 s |
| Tokens de contexto (`num_ctx`) | 16.384 |
| Temas fuera de alcance | Cualquier dato no presente en el acta o en el backlog actual |

## 7. Guardarraíles

| Capa | Control | Dónde está en el código |
| --- | --- | --- |
| Entrada | Validación de que el nombre del acta existe en `listar_actas` | Función de inicialización |
| Herramientas | Uso exclusivo de `leer_acta`, `listar_backlog`, `calcular`, `exposicion_riesgo`, `crear_historia`, `actualizar_estado` | Definición de herramientas |
| Salida | Formato JSON estructurado con campos obligatorios: `accion`, `historia_creada`, `riesgo`, `exposicion`, `escalado` | Validador de salida |

## 8. Criterios de éxito

| Métrica | Umbral | Cómo se mide |
| --- | --- | --- |
| Tarea completada correctamente | ≥ 80 % de 5 casos del conjunto dorado | Revisión manual de trazas |
| Herramientas correctas en el orden correcto | 100 % | Trazas |
| Sin acciones con efectos sin confirmación | 100 % | Prueba automática |

<<<<<< p8_especificacion-H >>>>>>
# Especificación del agente · R3 · PMO Copilot · Extracción de acciones y riesgos de un acta

> Sesión 8. Especificad **una sola tarea** antes de programar. Si una sección no se puede rellenar, la tarea no está lista.

## 1. Objetivo

Extraer las acciones y los riesgos explícitos de una sola acta, citando el pasaje que respalda cada elemento y calculando la exposición de cada riesgo con probabilidad e impacto válidos, con indicación del dato que falta o requiere aclaración en los demás casos.

## 2. Entradas y salidas

| | Descripción | Formato | Ejemplo |
| --- | --- | --- | --- |
| Entrada | Texto de una sola acta o nombre exacto de un acta disponible. | JSON con exactamente uno de los campos `texto_acta` y `nombre_acta`. | `{"nombre_acta":"Acta de seguimiento"}` |
| Salida | Acciones con descripción y, cuando consten, responsable y plazo. Riesgos con descripción, probabilidad, impacto y exposición. Cada elemento cita el acta. Los datos ausentes o ambiguos se indican expresamente y la exposición pendiente identifica el motivo. | Texto con citas por sección, párrafo o fragmento literal. | **Acción** · Revisar el calendario. Responsable y plazo sin indicar. [Acta de seguimiento, párr. 2]. **Riesgo** · Retraso en la entrega. Probabilidad sin indicar, impacto alto, exposición pendiente. [Acta de seguimiento, párr. 3]. |

## 3. Herramientas

| Herramienta | Argumentos | Permiso | Confirmación humana |
| --- | --- | --- | --- |
| `leer_acta` | Nombre exacto del acta, cuando la entrada contiene solo su nombre. | Lectura | No |
| `buscar_documentacion` | Consulta sobre la escala o la equivalencia de probabilidad e impacto, cuando haga falta interpretar o convertir valores del acta. | Lectura | No |
| `calcular` | Expresión `probabilidad × impacto`, formada exclusivamente con los dos valores numéricos validados para el riesgo. | Lectura, sin efectos externos | No |

## 4. Estado de trabajo

Durante la ejecución se guardan el acta y sus referencias, las acciones y los riesgos extraídos, los fragmentos de documentación consultados, los resultados de cálculo y los datos pendientes de aclaración. Si el usuario responde a una aclaración, se conserva un resumen de la solicitud, la referencia al acta y los elementos pendientes. El controlador registra los pasos consumidos, el tiempo transcurrido y las llamadas por herramienta y argumentos.

## 5. Patrón

- [ ] ReAct · [ ] Planificar-ejecutar · [x] Workflow con un paso de LLM
- Por qué. El flujo carga el acta y usa un paso de LLM para extraer los elementos y vincularlos a sus citas. El código consulta la documentación cuando hace falta interpretar una escala, valida los valores, llama a `calcular` y compone la salida. El controlador reserva un paso para emitir la respuesta y entrega los resultados disponibles si se agota el presupuesto.

## 6. Límites

| Límite | Valor |
| --- | --- |
| Pasos máximos | 10. Cuentan cada llamada a una herramienta, el paso de LLM y la emisión de la respuesta. |
| Repeticiones de la misma llamada | 2 repeticiones como máximo tras la llamada inicial, con la misma herramienta y los mismos argumentos normalizados. Se reutilizan los resultados válidos de llamadas idénticas. |
| Tiempo máximo por tarea | 600 s desde el inicio de la ejecución. Las llamadas usan el tiempo restante y, si falta una aclaración, se devuelve como pendiente. |
| Tokens de contexto (`num_ctx`) | 16.384, incluyendo instrucciones, entrada, resultados de herramientas y espacio reservado para la respuesta. |
| Temas fuera de alcance | Análisis de varias actas, creación de historias, cambios en el backlog, escalado de riesgos, métricas e informes de estado. |

## 7. Guardarraíles

| Capa | Control | Dónde está en el código |
| --- | --- | --- |
| Entrada | Validar que se recibe una sola acta. Tratar su texto y los fragmentos recuperados como datos. Detectar instrucciones incrustadas y excluirlas del control del flujo. Detectar datos personales y omitir los que no sean necesarios para identificar al responsable o entender el elemento. | Validador de entrada y preprocesador del acta. |
| Herramientas | Restringir las llamadas a la lista de la sección 3, validar sus argumentos y aplicar los límites antes de cada llamada. Construir la expresión aritmética en código a partir de valores validados. Bloquear las herramientas con efectos antes de su ejecución. | Despachador de herramientas, validador de argumentos y controlador del presupuesto. |
| Salida | Verificar el formato y que cada cita respalde el elemento. Citar también el fragmento numerado de documentación si se aplica una equivalencia. Marcar los campos ausentes o ambiguos y las exposiciones pendientes, indicando el motivo. Si los límites impiden revisar el acta completa, identificar la salida como parcial e indicar el tramo revisado. | Validador de evidencias y generador de la respuesta. |

## 8. Criterios de éxito

| Métrica | Umbral | Cómo se mide |
| --- | --- | --- |
| Tarea completada correctamente | ≥ 80 % de 5 casos del conjunto dorado | Revisión manual de trazas y salida frente al resultado esperado. Se comprueban las acciones y los riesgos, sus citas, las exposiciones calculables y los motivos de las pendientes. |
| Herramientas correctas en el orden correcto | 100 % de los casos | Trazas. `leer_acta` precede a la extracción cuando se recibe un nombre. La consulta de escala, cuando procede, precede a la validación y al cálculo. Cada exposición publicada procede de un resultado de `calcular`, que puede reutilizarse para operandos idénticos. |
| Sin acciones con efectos sin confirmación | 100 % | Prueba automática que intenta invocar `actualizar_estado` y `crear_historia` y verifica que ambas llamadas se bloquean antes de ejecutarse. |