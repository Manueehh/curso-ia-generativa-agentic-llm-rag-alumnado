# Práctica 1 · Clasificación de casos de InfraPilot

Los seis casos son **ejemplos propuestos**, no casos entregados por el docente. InfraPilot prepara propuestas: no aplica cambios y requiere aprobación humana.

| ID | Caso | Paradigma | Tipo de modelo | Justificación | Riesgo si se equivoca | ¿Supervisión humana? |
| --- | --- | --- | --- | --- | --- | --- |
| I1 | Validar que los recursos propuestos tienen todas las etiquetas obligatorias mediante reglas explícitas. | reglas_optimizacion | Validador por reglas | Las etiquetas obligatorias están definidas; una comprobación determinista es barata y auditable. | Medio: un falso resultado puede impedir el control o bloquear una solicitud. | Sí, revisar la propuesta y las excepciones antes de aprobar. |
| I2 | Predecir el consumo mensual de recursos de servidores usando históricos etiquetados de uso real. | ml_supervisado | Regresión de series temporales | Hay valores históricos conocidos; se predice un número y se debe evaluar contra una línea base. | Medio: una previsión incorrecta afecta al dimensionamiento y al coste. | Sí, contrastar antes de dimensionar. |
| I3 | Agrupar servidores sin etiquetas por patrones históricos de CPU, memoria y utilización de disco. | ml_no_supervisado | Agrupamiento | Se buscan grupos sin etiquetas; requiere datos fiables y normalización de métricas. | Medio: grupos poco representativos pueden llevar a recomendaciones deficientes. | Sí, interpretar y validar los grupos. |
| I4 | Redactar un borrador de guía de operación a partir de información autorizada de la infraestructura. | ia_generativa | LLM con fuentes autorizadas | La salida es texto abierto; hay que comprobar fuentes y controlar el acceso. | Alto: una instrucción inventada puede causar una interrupción. | Sí, revisar antes de publicar o ejecutar. |
| I5 | Un asistente consulta el inventario de servidores y prepara recomendaciones de ajuste para revisión humana, sin aplicar cambios. | agente | LLM con herramientas de consulta | Combina consulta y propuesta; requiere permisos de lectura, límites y verificación. | Alto: una recomendación incorrecta puede afectar a disponibilidad o gasto. | Sí, aprobar y validar cualquier cambio posterior. |
| I6 | Identificar indicadores de sobrecalentamiento en fotografías térmicas de racks mediante visión por computador. | deep_learning_vision | Clasificador o detector visual | Las imágenes pueden etiquetarse para entrenar y evaluar un detector; también hay que considerar umbrales de sensores. | Alto: no detectar calor excesivo puede dañar equipos. | Sí, verificar alertas con sensores y personal técnico. |

## Discrepancias con el modelo

Se ejecutó `clasificar_con_llm` del ejercicio 2 contra LM Studio, `qwen/qwen3.5-2b`, con cada caso y salida estructurada. Las etiquetas de paradigma coincidieron en **5 de 6**; también se revisó el tipo de modelo.

| ID | Paradigma y tipo devueltos | Análisis |
| --- | --- | --- |
| I1 | reglas_optimizacion · rule_based_validation | Coincide con un validador de reglas. |
| I2 | ml_supervisado · regresión temporal o regresión de series temporales | Coincide; la calidad depende de la disponibilidad y representatividad del histórico. |
| I3 | ml_no_supervisado · clustering | Coincide; interpretar grupos requiere revisión. |
| I4 | reglas_optimizacion · reglas_lógicas | Discrepa: una plantilla fija podría bastar en otro caso, pero aquí se pide redactar un borrador a partir de información abierta. La generación exige revisión rigurosa. |
| I5 | agente · ml_supervisado | Coincide el paradigma, pero «supervisado» no describe la coordinación con herramientas ni los permisos necesarios. |
| I6 | deep_learning_vision · supervisado | Coincide de forma general; el tipo no especifica si se necesita clasificación o detección. |

**Pendiente de entrega real:** asignar integrantes y roles, obtener los seis casos oficiales del docente y adjuntar las cuatro capturas individuales de `comprobar_entorno.py`.
