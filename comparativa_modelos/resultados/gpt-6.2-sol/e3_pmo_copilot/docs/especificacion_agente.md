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