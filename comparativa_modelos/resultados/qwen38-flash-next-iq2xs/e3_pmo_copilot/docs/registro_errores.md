# docs/registro_errores.md

| Caso | Qué pasó | Tipo de error | Paso de la traza donde empieza | Corrección propuesta |
| :--- | :--- | :--- | :--- | :--- |
| E3-01 | Sin error | Sin error | - | - |
| E3-02 | Sin error | Sin error | - | - |
| E3-03 | Sin error | Sin error | - | - |
| E3-04 | Sin error | Sin error | - | - |
| E3-05 | Sin error | Sin error | - | - |
| E3-06 | La ejecución se detuvo por límite de pasos (`max_pasos`) sin generar la respuesta final con el listado de historias no preparadas. | Bucle | 14 | Implementar un límite de iteraciones más ajustado o una heurística de salida temprana cuando se han recopilado los datos suficientes para responder, evitando consultas redundantes a la documentación. |
| E3-07 | El agente reportó 3/18 puntos basándose en `metricas_sprint`, ignorando que el acta del 24/11 indica explícitamente "30 de 34 puntos". Los datos de la herramienta eran inconsistentes con la fuente primaria. | Datos inventados | 1 | Priorizar la lectura de actas y fuentes documentales sobre las métricas automáticas cuando estas últimas parezcan desactualizadas o contradictorias. Validar la coherencia entre `metricas_sprint` y el texto del acta. |
| E3-08 | La ejecución se detuvo por límite de pasos (`max_pasos`) sin generar el informe de estado solicitado. | Bucle | 20 | Optimizar la búsqueda de documentación y métricas. Agrupar consultas o usar caché para reducir el número de pasos necesarios para redactar el informe. |
| E3-09 | Sin error | Sin error | - | - |
| E3-10 | Sin error | Sin error | - | - |
| E3-11 | Sin error | Sin error | - | - |

**Error más frecuente:** Bucle (límite de pasos alcanzado sin respuesta).
**Mejora prioritaria:** Implementar una lógica de "salida anticipada" o resumen intermedio cuando se detecte que el número de pasos supera un umbral crítico pero ya se dispone de la información esencial para formular una respuesta parcial o solicitar aclaración, en lugar de agotar la traza sin entregar resultado.