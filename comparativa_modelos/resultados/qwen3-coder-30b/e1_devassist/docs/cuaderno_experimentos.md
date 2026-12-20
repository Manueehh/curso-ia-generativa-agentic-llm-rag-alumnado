# docs/cuaderno_experimentos.md

## 1) Tokens en español, inglés, código y documentos

**Hipótesis:** La cantidad de tokens varía significativamente entre idiomas y tipos de contenido.

**Método:** Se analizaron los tokens de los textos en español, inglés, código y documentos de guía.

**Resultados:**

| Tipo de texto             | Caracteres | Palabras | Tokens |
|---------------------------|------------|----------|--------|
| Español                   | 62         | 10       | 19     |
| Inglés                    | 61         | 9        | 12     |
| Código                    | 307        | 33       | 110    |
| 04_guia_estilo_python.md  | 3061       | 456      | 908    |
| 05_arquitectura_referencia.md | 2325   | 352      | 634    |
| 08_procedimiento_gestion_cambios.md | 1891 | 320    | 554    |

**Conclusión:** Los documentos técnicos tienen una densidad de tokens alta. Para el asistente, es importante manejar correctamente los contextos largos.

---

## 2) Memoria de tres modelos con tres contextos

**Hipótesis:** La memoria del modelo afecta el rendimiento en contextos de diferentes tamaños.

**Método:** Se evaluaron tres modelos (granite4:micro, gemma3:4b, qwen3:4b) con tres contextos (4096, 8192, 16384).

**Resultados:**

| Modelo           | Contexto | Memoria Total (GB) | Memoria en GPU (GB) |
|------------------|----------|--------------------|---------------------|
| granite4:micro   | 4096     | 2.51               | 2.51                |
| granite4:micro   | 8192     | 2.93               | 2.93                |
| granite4:micro   | 16384    | 3.61               | 3.61                |
| gemma3:4b        | 4096     | 2.88               | 2.88                |
| gemma3:4b        | 8192     | 3.04               | 3.04                |
| gemma3:4b        | 16384    | 3.06               | 3.06                |
| qwen3:4b         | 4096     | 3.19               | 3.19                |
| qwen3:4b         | 8192     | 3.89               | 3.89                |
| qwen3:4b         | 16384    | 5.11               | 5.11                |

**Conclusión:** Los modelos Qwen3 ofrecen mayor memoria en contextos más largos. Para el asistente, se recomienda Qwen3:4b con num_ctx = 16384.

---

## 3) La aguja en el pajar

**Hipótesis:** La localización de información en documentos largos es más rápida con mayor contexto.

**Método:** Se midió el tiempo de búsqueda en documentos de 3675 y 12805 tokens a diferentes posiciones (0.1, 0.5, 0.9).

**Resultados:**

| Tokens | Posición | Encontrado | Segundos |
|--------|----------|------------|----------|
| 3675   | 0.1      | Sí         | 7.81     |
| 3675   | 0.5      | Sí         | 7.06     |
| 3675   | 0.9      | Sí         | 5.10     |
| 12805  | 0.1      | Sí         | 23.30    |
| 12805  | 0.5      | Sí         | 16.92    |
| 12805  | 0.9      | Sí         | 12.77    |

**Conclusión:** A mayor contexto, menor tiempo de búsqueda. Para el asistente, se recomienda usar num_ctx = 16384 para documentos largos.

---

## 4) Diversidad con tres temperaturas

**Hipótesis:** La temperatura afecta la diversidad de respuestas.

**Método:** Se evaluaron tres temperaturas (0.0, 0.7, 1.2) con cinco preguntas.

**Resultados:**

| Temperatura | Respuestas                          | Distintas |
|-------------|-------------------------------------|-----------|
| 0.0         | DevStyle, DevStyle, DevStyle, DevStyle, DevStyle | 1         |
| 0.7         | DevStyle, DevStyle, DevStyle, Atlántica DevAssist, Atlántica DevAssist | 2         |
| 1.2         | Atlántica DevAssist, DevStyle, Atlántica DevAssistant, DevStyle, Atlántica DevGuide | 4         |

**Conclusión:** A mayor temperatura, mayor diversidad. Para tareas de consistencia, usar temperatura 0.0. Para exploración, usar 1.2.

---

## 5) Velocidad local frente al servidor compartido

**Hipótesis:** El rendimiento local es más rápido que el servidor compartido.

**Método:** Se midió la velocidad de salida en tokens por segundo en local.

**Resultados:**

| Métrica              | Valor         |
|----------------------|---------------|
| Tokens de salida     | 263           |
| Segundos             | 10.5          |
| Tokens por segundo   | 24.9          |
| Servidor compartido  | Sin medir     |

**Conclusión:** El rendimiento local es adecuado para tareas rápidas. Para tareas intensivas, se recomienda usar el servidor compartido.

---

## Decisiones para el asistente

- **Modelo:** Qwen3:4b por su memoria y rendimiento en contextos largos.
- **num_ctx:** 16384 para manejar documentos completos.
- **Temperatura:** 0.0 para tareas de consistencia, 1.2 para exploración.
- **Uso local:** Para tareas rápidas y sin necesidad de RAG.
- **RAG:** Requerido para búsquedas profundas en documentos.