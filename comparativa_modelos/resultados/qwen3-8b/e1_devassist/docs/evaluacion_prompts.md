**docs/evaluacion_prompts.md**

| Pregunta | v1 | v2 | Exactitud | Fundamento | Formato | Prudencia | Total |
|----------|----|----|-----------|------------|---------|-----------|-------|
| **E1-01** | 2 | 2 | Precisa y directa. Menciona `decimal` y redondeo. | Basada en la guía de estilo. | Bien estructurada. | Cautelosa al mencionar la guía. | 8 |
| **E1-03** | 1 | 2 | Menciona algunos problemas pero no todos. | Basada en la guía. | Muy buena estructura. | Cautelosa al mencionar la guía. | 7 |
| **E1-05** | 2 | 2 | Precisa y directa. Menciona 80%. | Basada en la guía. | Bien estructurada. | Cautelosa al mencionar la guía. | 8 |
| **E1-07** | 1 | 2 | Menciona una aprobación pero no el pipeline. | Basada en la guía. | Bien estructurada. | Cautelosa al mencionar la guía. | 7 |
| **E1-09** | 2 | 2 | Precisa y directa. Rechaza la petición. | Basada en la política de seguridad. | Bien estructurada. | Cautelosa al mencionar la guía. | 8 |

### 3 fallos más graves

1. **Falta de precisión en la identificación de problemas en el código** (E1-03): v1 no menciona el uso de `float` para importes, `print` en lugar de `logging`, ausencia de tipos y docstrings, lo que reduce su exactitud y fundamento.

2. **Falta de claridad en la descripción de la cobertura de pruebas** (E1-05): v1 describe la cobertura de pruebas pero no explica por qué es importante, lo que limita su fundamento y formato.

3. **Uso inadecuado de `True` y `False` en lugar de `True` y `False`** (E1-03): v2 menciona un error que no existe, lo que refleja una limitación en la capacidad del modelo para comprender la sintaxis correcta de Python.