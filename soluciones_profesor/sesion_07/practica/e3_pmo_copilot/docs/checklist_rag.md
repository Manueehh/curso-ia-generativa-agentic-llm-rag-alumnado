# Checklist de calidad del RAG · PMO Copilot

Medición con Ollama local, `embeddinggemma` y `gemma3:4b` estructurado, 4 fragmentos como máximo. Se evaluaron 14 preguntas con fuente y 5 sin fuente. [Evidencia por pregunta](resultados.json).

| Criterio | Valor | Umbral | ¿Cumple? |
| --- | ---: | ---: | --- |
| Recuperación de la fuente | 100 % (14/14) | ≥ 85 % | Sí |
| Abstención sin fuente | 80 % (4/5) | 100 % | No |
| Cita de la fuente correcta | 100 % (14/14) | ≥ 80 % | Sí |
| Cobertura de términos esperados | 73,0 % | ≥ 50 % | Sí |
| Latencia p95 | 24,443 s | ≤ 30 s | Sí |

El 85 % exige localizar la fuente en la gran mayoría de consultas. La abstención exige el 100 % para evitar presentar afirmaciones sin respaldo. El 80 % de citas exige trazabilidad en la mayoría de respuestas. La cobertura del 50 % admite variaciones de redacción y se interpreta con los ejemplos. El objetivo de 30 s de p95 se fija para una consulta interactiva con el modelo ya cargado.

**Abstención pendiente de corrección.** En E3-R16 se preguntó por la reunión del 1 de diciembre. El modelo atribuyó a ese día decisiones del acta del 17 de noviembre. La búsqueda trajo actas de fechas próximas y el generador aceptó una cita válida sin comprobar la fecha solicitada. La acción prevista es resolver la fecha de la reunión, aplicar un filtro exacto de fecha y tipo de documento en Chroma y abstenerse si no hay acta coincidente. Si la fecha es ambigua, se debe pedir aclaración. Repetir E3-R16 y el conjunto completo antes de dar el criterio por cumplido.

En E3-R14 el modelo citó la fuente esperada entre cuatro referencias, pero respondió con datos del sprint en lugar de explicar la DoR. La métrica de cita comprueba presencia de la fuente, y la revisión del contenido detecta este error.
