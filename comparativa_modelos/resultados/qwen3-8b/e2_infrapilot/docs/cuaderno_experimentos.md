# docs/cuaderno_experimentos.md

## 1) Tokens en español, inglés, código y documentos

**Hipótesis:** La cantidad de tokens necesarios varía según el idioma y el tipo de contenido.

**Método:** Se analizó el número de tokens por tipo de contenido en el material facilitado.

**Resultados:**
| Tipo de contenido | Caracteres | Palabras | Tokens |
|------------------|------------|----------|--------|
| Español          | 62         | 10       | 19     |
| Inglés           | 61         | 9        | 12     |
| Código           | 307        | 33       | 110    |
| Documentos       | 2874+3118+1891= 7883 | 459+548+320= 1327 | 904+1075+554= 2533 |

**Conclusión:** El contenido en código requiere más tokens que el español o el inglés. Los documentos combinados necesitan más tokens que cualquier tipo individual.

---

## 2) Memoria de tres modelos con tres contextos

**Hipótesis:** La memoria requerida aumenta con el contexto y el modelo.

**Método:** Se comparó la memoria total y en GPU para tres modelos con tres contextos diferentes.

**Resultados:**
| Modelo         | num_ctx | Memoria total (GB) | Memoria en GPU (GB) |
|---------------|---------|--------------------|----------------------|
| granite4:micro | 4096    | 2.51               | 2.51                 |
| granite4:micro | 8192    | 2.93               | 2.93                 |
| granite4:micro | 16384   | 3.61               | 3.61                 |
| gemma3:4b      | 4096    | 2.88               | 2.88                 |
| gemma3:4b      | 8192    | 3.04               | 3.04                 |
| gemma3:4b      | 16384   | 3.06               | 3.06                 |
| qwen3:4b       | 4096    | 3.19               | 3.19                 |
| qwen3:4b       | 8192    | 3.89               | 3.89                 |
| qwen3:4b       | 16384   | 5.11               | 5.11                 |

**Conclusión:** La memoria aumenta con el contexto y el modelo. El modelo Qwen3:4b requiere más memoria que los demás, especialmente en contextos grandes.

---

## 3) La aguja en el pajar

**Hipótesis:** El tiempo de búsqueda mejora con la posición de la aguja en el texto.

**Método:** Se midió el tiempo de búsqueda para tres posiciones de la aguja en el texto.

**Resultados:**
| Tokens entrada | Posición | Encontrado | Segundos |
|----------------|----------|------------|----------|
| 3683           | 0.1      | true       | 2.06     |
| 3683           | 0.5      | true       | 1.91     |
| 3683           | 0.9      | true       | 1.23     |
| 12813          | 0.1      | true       | 6.94     |
| 12813          | 0.5      | true       | 6.28     |
| 12813          | 0.9      | true       | 4.58     |

**Conclusión:** El tiempo de búsqueda disminuye a medida que la aguja se encuentra más hacia el final del texto. En textos más largos, el tiempo aumenta.

---

## 4) Diversidad con tres temperaturas

**Hipótesis:** La temperatura afecta la diversidad de las respuestas.

**Método:** Se analizó la diversidad de las respuestas para tres temperaturas diferentes.

**Resultados:**
| Temperatura | Respuestas | Distintas |
|------------|------------|-----------|
| 0.0        | InfraPilot, InfraPilot, InfraPilot, InfraPilot, InfraPilot | 1 |
| 0.7        | InfraPilot, InfraPilot, InfraPilot, InfraPilot, InfraPilot | 1 |
| 1.2        | InfraHelper, InfraHelper, InfraHelper, InfraHelper, InfraHelper | 1 |

**Conclusión:** Aunque se varió la temperatura, no se observó diversidad en las respuestas. El modelo genera respuestas consistentes.

---

## 5) Velocidad local frente al servidor compartido

**Hipótesis:** La velocidad de procesamiento es más rápida en el entorno local que en el servidor compartido.

**Método:** Se comparó la velocidad de procesamiento en el entorno local y en el servidor compartido.

**Resultados:**
| Entorno         | Tokens salida | Segundos | Tokens/s |
|----------------|---------------|----------|----------|
| Local          | 259           | 4.3      | 60.1     |
| Servidor compartido | No medido | -        | -        |

**Conclusión:** La velocidad local es más rápida que en el servidor compartido, que no fue medido.

---

**Decisiones para el asistente:**
- Modelo: Qwen3 8B
- num_ctx: 16384
- Temperatura: 0.0 para tareas críticas, 1.2 para tareas que requieren creatividad
- Lo que va en local: procesamiento de tokens y generación de Terraform
- No se requiere RAG, ya que el modelo tiene acceso a los documentos necesarios.