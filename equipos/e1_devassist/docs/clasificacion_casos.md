# Práctica 1 · Clasificación de casos de DevAssist

Los seis casos son **ejemplos propuestos**, no casos entregados por el docente. Los riesgos suponen que las propuestas se revisan antes de usarse y que las pruebas se ejecutan aisladas.

| ID | Caso | Paradigma | Tipo de modelo | Justificación | Riesgo si se equivoca | ¿Supervisión humana? |
| --- | --- | --- | --- | --- | --- | --- |
| D1 | Comprobar en cada cambio Python que los nombres de funciones cumplen un patrón fijo mediante reglas explícitas. | reglas_optimizacion | Validador por reglas | El patrón es conocido; no hacen falta datos de entrenamiento y la comprobación es barata y reproducible. | Bajo: un falso aviso retrasa la revisión. | No por comprobación; mantener la regla y permitir revisión de falsos positivos. |
| D2 | Predecir si un cambio de código provocará un fallo usando cambios históricos etiquetados con el resultado de sus pruebas. | ml_supervisado | Clasificador binario | Hay ejemplos etiquetados; requiere datos representativos y evaluación frente a alternativas sencillas. | Alto: un falso negativo puede dejar pasar un fallo. | Sí, la predicción no sustituye pruebas ni revisión. |
| D3 | Agrupar cambios de código sin etiquetas según sus métricas de tamaño, archivos afectados y complejidad. | ml_no_supervisado | Agrupamiento | Sin etiquetas se buscan grupos; hay que normalizar métricas y validar su utilidad. | Bajo: un grupo inadecuado puede confundir el análisis. | Sí, para interpretar los grupos antes de tomar decisiones. |
| D4 | Redactar borradores de documentación de funciones a partir de código y descripciones existentes. | ia_generativa | LLM de código | Se genera lenguaje abierto; requiere controlar el acceso al código y revisar los borradores. | Medio: puede inventar comportamiento o exponer código. | Sí, verificar contra el código antes de publicar. |
| D5 | Un asistente consulta archivos del repositorio, ejecuta pruebas aisladas y propone una revisión para aprobación humana sin modificar código. | agente | LLM con herramientas y aprobación | Coordina lecturas y ejecución aislada; exige límites de permisos y mayor coste de integración. | Alto: una prueba insegura o revisión errónea puede afectar al entorno o al producto. | Sí, aprobar la propuesta y controlar el aislamiento. |
| D6 | Leer con OCR el texto de capturas de pantalla de errores de una aplicación. | deep_learning_vision | OCR | La entrada es una imagen; conviene evaluar OCR especializado antes de usar un LLM multimodal. | Medio: el texto mal leído puede inducir un diagnóstico incorrecto. | Sí, contrastar con la captura antes de actuar. |

## Discrepancias con el modelo

Se ejecutó `clasificar_con_llm` del ejercicio 2 contra LM Studio, `qwen/qwen3.5-2b`, con cada caso y salida estructurada. Las etiquetas de paradigma coincidieron en **6 de 6**; esto no valida automáticamente el tipo de modelo ni la justificación.

| ID | Paradigma y tipo devueltos | Análisis |
| --- | --- | --- |
| D1 | reglas_optimizacion · reglas_explicitas | Coincide; una regla fija basta. |
| D2 | ml_supervisado · reglas_optimizacion | Coincide el paradigma, pero el tipo es inconsistente: un clasificador entrenado con etiquetas es una propuesta más clara. |
| D3 | ml_no_supervisado · clustering | Coincide, sujeto a validar las características. |
| D4 | ia_generativa · LLM | Coincide; debe revisarse la fidelidad al código. |
| D5 | agente · ml_supervisado | Coincide el paradigma, pero no basta decir «supervisado»: hacen falta herramientas y controles de ejecución. |
| D6 | deep_learning_vision · OCR-based vision model | Coincide como opción de visión; no todo OCR requiere necesariamente aprendizaje profundo. |

**Pendiente de entrega real:** asignar integrantes y roles, obtener los seis casos oficiales del docente y adjuntar las cuatro capturas individuales de `comprobar_entorno.py`.
