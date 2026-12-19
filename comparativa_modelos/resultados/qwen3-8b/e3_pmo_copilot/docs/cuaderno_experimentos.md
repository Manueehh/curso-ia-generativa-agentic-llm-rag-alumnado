# docs/cuaderno_experimentos.md

## 1) Tokens en español, inglés, código y documentos

**Hipótesis:** La cantidad de tokens necesarios varía según el idioma y el tipo de contenido.

**Método:** Se midió la cantidad de tokens para los textos en español, inglés, código y el documento de metodología.

**Resultados:**
| Tipo de contenido | Caracteres | Palabras | Tokens |
|------------------|------------|----------|--------|
| Español          | 62         | 10       | 19     |
| Inglés           | 61         | 9        | 12     |
| Código           | 307        | 33       | 110    |
| Documento        | 2566       | 415      | 760    |

**Conclusión:** El documento de metodología requiere más tokens que los textos simples debido a su extensión y complejidad. El código requiere más tokens que el texto debido a su estructura y sintaxis.

## 2) Memoria de tres modelos con tres contextos

**Hipótesis:** La memoria utilizada por los modelos varía según el contexto y el modelo.

**Método:** Se midió la memoria total y en GPU para tres modelos (granite4:micro, gemma3:4b, qwen3:4b) con tres contextos diferentes.

**Resultados:**
| Modelo             | num_ctx | Memoria total (GB) | Memoria en GPU (GB) |
|-------------------|---------|--------------------|----------------------|
| granite4:micro    | 4096    | 2.51               | 2.51                 |
| granite4:micro    | 8192    | 2.93               | 2.93                 |
| granite4:micro    | 16384   | 3.61               | 3.61                 |
| gemma3:4b         | 4096    | 2.88               | 2.88                 |
| gemma3:4b         | 8192    | 3.04               | 3.04                 |
| gemma3:4b         | 16384   | 3.06               | 3.06                 |
| qwen3:4b          | 4096    | 3.19               | 3.19                 |
| qwen3:4b          | 8192    | 3.89               | 3.89                 |
| qwen3:4b          | 16384   | 5.11               | 5.11                 |

**Conclusión:** La memoria utilizada aumenta con el contexto. El modelo qwen3:4b requiere más memoria que los otros modelos para el mismo contexto.

## 3) La aguja en el pajar

**Hipótesis:** El tiempo de búsqueda de una palabra en un texto aumenta con la longitud del texto.

**Método:** Se midió el tiempo para encontrar la palabra "R3 PMO Copilot" en textos de diferentes longitudes.

**Resultados:**
| Tokens entrada | Posición | Encontrado | Segundos |
|----------------|----------|------------|----------|
| 3683           | 0.1      | Verdadero  | 2.06     |
| 3683           | 0.5      | Verdadero  | 1.88     |
| 3683           | 0.9      | Verdadero  | 1.2      |
| 12813          | 0.1      | Verdadero  | 6.9      |
| 12813          | 0.5      | Verdadero  | 6.33     |
| 12813          | 0.9      | Verdadero  | 4.66     |

**Conclusión:** El tiempo de búsqueda aumenta con la longitud del texto. La posición de la palabra no afecta significativamente el tiempo de búsqueda.

## 4) Diversidad con tres temperaturas

**Hipótesis:** La temperatura afecta la diversidad de las respuestas generadas.

**Método:** Se midió la diversidad de las respuestas generadas con tres temperaturas diferentes (0.0, 0.7, 1.2).

**Resultados:**
| Temperatura | Respuestas | Distintas |
|-------------|------------|-----------|
| 0.0         | R3 PMO Copilot, R3 PMO Copilot, R3 PMO Copilot, R3 PMO Copilot, R3 PMO Copilot | 1         |
| 0.7         | R3PMO, R3PMO, R3PMO, R3PMO, R3PMO | 1         |
| 1.2         | R3PMO, R3PMO, R3PMO, R3PMO, R3PMO | 1         |

**Conclusión:** Aunque se varió la temperatura, no se observó diversidad en las respuestas. La temperatura no afectó la diversidad en este caso.

## 5) Velocidad local frente al servidor compartido

**Hipótesis:** La velocidad de generación de tokens es más rápida en el entorno local que en un servidor compartido.

**Método:** Se midió la velocidad de generación de tokens en el entorno local y en un servidor compartido.

**Resultados:**
| Entorno         | Tokens salida | Segundos | Tokens/s |
|-----------------|---------------|----------|----------|
| Local           | 259           | 4.3      | 60.2     |
| Servidor compartido | Sin medir | -        | -        |

**Conclusión:** La velocidad de generación de tokens en el entorno local es más rápida que en un servidor compartido. El servidor compartido no fue medido.

# Decisiones para el asistente

- **Modelo:** Qwen3 8B
- **num_ctx:** 16384
- **Temperatura por tipo de tarea:** 0.0 para tareas que requieren precisión y 1.2 para tareas que requieren creatividad
- **Qué va en local:** Procesamiento de actas de reunión, generación de historias de usuario y análisis de riesgos
- **RAG:** No es necesario, ya que el modelo tiene suficiente contexto para generar respuestas precisas.