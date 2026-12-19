# Práctica 1 · Clasificación de casos de PMO Copilot

Los seis casos son **ejemplos propuestos**, no casos entregados por el docente. Las actas pueden contener información sensible y los cambios en el backlog requieren confirmación humana.

| ID | Caso | Paradigma | Tipo de modelo | Justificación | Riesgo si se equivoca | ¿Supervisión humana? |
| --- | --- | --- | --- | --- | --- | --- |
| P1 | Marcar hitos vencidos comparando las fechas de entrega con la fecha actual mediante una regla fija. | reglas_optimizacion | Comparación de fechas | La regla es explícita; es más barata y verificable que entrenar un modelo. | Bajo: un aviso erróneo puede corregirse si no modifica el estado oficial. | No por aviso; sí al corregir fechas o cambiar estados oficiales. |
| P2 | Estimar la probabilidad de retraso de un proyecto usando proyectos históricos etiquetados como retrasados o no. | ml_supervisado | Clasificador probabilístico | Existen etiquetas binarias; se necesita evaluar y calibrar las probabilidades, además de revisar sesgos. | Alto: una predicción errónea puede alterar prioridades y recursos. | Sí, no decidir asignaciones solo con la predicción. |
| P3 | Agrupar incidencias de proyectos sin etiquetas según su duración, prioridad y equipo responsable. | ml_no_supervisado | Agrupamiento | No se conocen grupos de salida; se exploran patrones y se validan con expertos. | Medio: grupos engañosos pueden orientar mal el seguimiento. | Sí, interpretar antes de priorizar. |
| P4 | Redactar un resumen de una reunión a partir de su transcripción, para revisión por el responsable. | ia_generativa | LLM de resumen | Se genera texto abierto a partir de la transcripción; debe contrastarse con la fuente. | Medio: puede omitir acuerdos o asignar responsables incorrectos. | Sí, revisar antes de difundir. |
| P5 | Un asistente consulta el backlog y las actas, propone nuevas historias y pide confirmación humana antes de registrarlas. | agente | LLM con herramientas y aprobación | Orquesta consulta y propuesta de escritura; precisa permisos limitados y confirmación. | Alto: una historia incorrecta o duplicada puede alterar el trabajo del equipo. | Sí, confirmar cada cambio antes de registrarlo. |
| P6 | Extraer mediante OCR el texto impreso de actas escaneadas para su posterior revisión. | deep_learning_vision | OCR | La entrada es una imagen; se debe medir la precisión del reconocimiento y proteger los datos. | Medio: una transcripción errónea puede cambiar acuerdos o nombres. | Sí, contrastar el texto con el original. |

## Discrepancias con el modelo

Se ejecutó `clasificar_con_llm` del ejercicio 2 contra LM Studio, `qwen/qwen3.5-2b`, con cada caso y salida estructurada. Las etiquetas de paradigma coincidieron en **4 de 6**; también se revisó el tipo de modelo.

| ID | Paradigma y tipo devueltos | Análisis |
| --- | --- | --- |
| P1 | reglas_optimizacion · regla_fija | Coincide; conviene definir zona horaria y tratamiento de fechas ausentes. |
| P2 | ml_supervisado · reglas_optimizacion | Coincide el paradigma, pero el tipo no describe un clasificador probabilístico ni garantiza calibración. |
| P3 | ml_supervisado · reglas_optimizacion | Discrepa: se indica expresamente que no hay etiquetas; agrupamiento no supervisado es más adecuado. |
| P4 | ml_supervisado · redacción_auténtica | Discrepa: la tarea es generar un resumen; el tipo devuelto no es un modelo concreto. |
| P5 | agente · ml_supervisado | Coincide el paradigma, pero omite que las escrituras exigen aprobación y control de permisos. |
| P6 | deep_learning_vision · OCR-based model | Coincide como opción de visión; un OCR no tiene necesariamente que usar redes profundas. |

**Pendiente de entrega real:** asignar integrantes y roles, obtener los seis casos oficiales del docente y adjuntar las cuatro capturas individuales de `comprobar_entorno.py`.
