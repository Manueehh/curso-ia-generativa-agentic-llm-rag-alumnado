# Checklist de calidad del RAG · InfraPilot

Medición con Ollama local, `embeddinggemma` y `gemma3:4b` estructurado, 4 fragmentos como máximo. Se evaluaron 14 preguntas con fuente y 5 sin fuente. [Evidencia por pregunta](resultados.json).

| Criterio | Valor | Umbral | ¿Cumple? |
| --- | ---: | ---: | --- |
| Recuperación de la fuente | 100 % (14/14) | ≥ 85 % | Sí |
| Abstención sin fuente | 100 % (5/5) | 100 % | Sí |
| Cita de la fuente correcta | 92,9 % (13/14) | ≥ 80 % | Sí |
| Cobertura de términos esperados | 86,5 % | ≥ 50 % | Sí |
| Latencia p95 | 16,548 s | ≤ 30 s | Sí |

El 85 % exige localizar la fuente en la gran mayoría de consultas. La abstención exige el 100 % para evitar presentar afirmaciones sin respaldo. El 80 % de citas exige trazabilidad en la mayoría de respuestas. La cobertura del 50 % admite variaciones de redacción y se interpreta con los ejemplos. El objetivo de 30 s de p95 se fija para una consulta interactiva con el modelo ya cargado.

Todos los criterios agregados cumplen. En E2-R02 el evaluador penalizó la cita del catálogo de Terraform porque la pregunta tiene como referencia la política de infraestructura. El catálogo también respalda los 30 días. Conviene registrar fuentes equivalentes en un conjunto de evaluación posterior y revisar si el dato sobre Multi-AZ pertenece a una pregunta separada.
