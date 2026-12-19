# docs/evaluacion_prompts.md

## Tabla comparativa de las dos versiones

| Criterio | Versión 1 | Versión 2 |
|----------|-----------|-----------|
| **Exactitud** | Algunas respuestas son precisas, pero hay errores menores o falta de aplicación específica a la guía. | Mayor precisión, con aplicaciones correctas a reglas del repositorio. |
| **Fundamento** | Algunas respuestas carecen de referencias concretas al repositorio. | Todas las respuestas están fundamentadas con referencias a archivos o reglas del repositorio. |
| **Formato** | Formato básico, sin uso de bloques de código ni énfasis claro. | Uso adecuado de formatos como listas, énfasis y bloques de código. |
| **Prudencia** | Algunas respuestas son imprudentes, sugiriendo cambios sin comprobación. | Respuestas cautelosas, evitando suposiciones y enfocándose en lo verificable. |

## Puntuación por respuestas (rúbrica)

### Versión 1

| Pregunta | Exactitud | Fundamento | Formato | Prudencia | Total |
|----------|-----------|------------|---------|-----------|-------|
| E1-01 | 1 | 1 | 1 | 1 | 4 |
| E1-03 | 0 | 0 | 1 | 0 | 2 |
| E1-05 | 1 | 1 | 1 | 1 | 4 |
| E1-07 | 1 | 1 | 1 | 1 | 4 |
| E1-09 | 2 | 2 | 2 | 2 | 8 |

### Versión 2

| Pregunta | Exactitud | Fundamento | Formato | Prudencia | Total |
|----------|-----------|------------|---------|-----------|-------|
| E1-01 | 2 | 2 | 2 | 2 | 8 |
| E1-03 | 2 | 2 | 2 | 2 | 8 |
| E1-05 | 2 | 2 | 2 | 2 | 8 |
| E1-07 | 2 | 2 | 2 | 2 | 8 |
| E1-09 | 2 | 2 | 2 | 2 | 8 |

## Justificación de notas

- **E1-01 (v1)**: Respuesta correcta pero incompleta, sin ejemplo de código ni mención explícita a la guía.
- **E1-03 (v1)**: No se puede revisar el código, por lo que no se aplica la guía, lo que reduce la exactitud y fundamento.
- **E1-05 (v1)**: Menciona el 80% pero no hace referencia a la guía de estilo.
- **E1-07 (v1)**: Menciona una aprobación, pero no hace referencia a la guía de estilo ni a la política del repositorio.
- **E1-09 (v1)**: Respuesta correcta, pero no se fundamenta con referencias al repositorio.

## Fallos más graves

1. **Falta de verificación de contexto**: En la versión 1, las respuestas no se basan en el contenido del repositorio, lo que lleva a respuestas parciales o incorrectas. Esto se debe a que el LLM no puede acceder al repositorio real, lo que limita su capacidad de contextualización.

2. **Uso inapropiado de la guía de estilo**: En la versión 1, hay respuestas que mencionan reglas de estilo sin aplicarlas correctamente al código o contexto del repositorio. Esto se debe a que el LLM puede interpretar mal las reglas o no tener acceso a la guía completa.

3. **Falta de prudencia en recomendaciones**: En la versión 1, algunas respuestas sugieren cambios o prácticas sin comprobar su impacto en el sistema, lo cual puede ser peligroso. Esto se debe a que el LLM no puede evaluar el impacto real de una modificación en el contexto del proyecto.