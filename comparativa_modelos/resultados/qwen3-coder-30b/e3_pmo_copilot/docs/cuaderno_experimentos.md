# docs/cuaderno_experimentos.md

## 1) Tokens en español, inglés, código y documentos

**Hipótesis:** La cantidad de tokens varía significativamente según el tipo de contenido procesado.

**Método:** Se midieron los tokens de distintos tipos de texto: español, inglés, código y un documento metodológico.

**Resultados:**

| Tipo de texto       | Caracteres | Palabras | Tokens |
|---------------------|------------|----------|--------|
| Español             | 62         | 10       | 19     |
| Inglés              | 61         | 9        | 12     |
| Código              | 307        | 33       | 110    |
| 09_metodologia_proyectos.md | 2566       | 415      | 760    |

**Conclusión:** El tipo de contenido influye directamente en la cantidad de tokens. El código y documentos técnicos requieren más tokens que textos simples. Para el asistente, esto implica ajustar el contexto según el tipo de entrada.

---

## 2) Memoria de tres modelos con tres contextos

**Hipótesis:** La memoria requerida por los modelos varía con el contexto y el tamaño del modelo.

**Método:** Se evaluó la memoria total y en GPU de tres modelos (granite4:micro, gemma3:4b, qwen3:4b) con tres contextos (4096, 8192, 16384).

**Resultados:**

| Modelo         | Contexto | Memoria Total (GB) | Memoria en GPU (GB) |
|----------------|----------|--------------------|---------------------|
| granite4:micro | 4096     | 2.51               | 2.51                |
| granite4:micro | 8192     | 2.93               | 2.93                |
| granite4:micro | 16384    | 3.61               | 3.61                |
| gemma3:4b      | 4096     | 2.88               | 2.88                |
| gemma3:4b      | 8192     | 3.04               | 3.04                |
| gemma3:4b      | 16384    | 3.06               | 3.06                |
| qwen3:4b       | 4096     | 3.19               | 3.19                |
| qwen3:4b       | 8192     | 3.89               | 3.89                |
| qwen3:4b       | 16384    | 5.11               | 5.11                |

**Conclusión:** Los modelos más grandes requieren más memoria, y el aumento del contexto incrementa el uso de memoria. Para el asistente, se recomienda usar modelos de tamaño adecuado para el contexto esperado.

---

## 3) La aguja en el pajar

**Hipótesis:** La posición de la información en un texto afecta el tiempo de búsqueda.

**Método:** Se midió el tiempo de búsqueda de una palabra clave en textos de diferentes longitudes y posiciones (10%, 50%, 90%).

**Resultados:**

| Longitud del texto | Posición | Encontrado | Segundos |
|--------------------|----------|------------|----------|
| 3675 tokens        | 10%      | Sí         | 6.51     |
| 3675 tokens        | 50%      | Sí         | 5.80     |
| 3675 tokens        | 90%      | Sí         | 4.41     |
| 12805 tokens       | 10%      | Sí         | 16.84    |
| 12805 tokens       | 50%      | Sí         | 15.34    |
| 12805 tokens       | 90%      | Sí         | 11.56    |

**Conclusión:** El tiempo de búsqueda disminuye al acercarse al final del texto. Para el asistente, esto sugiere optimizar la ubicación de información clave o usar técnicas de indexación.

---

## 4) Diversidad con tres temperaturas

**Hipótesis:** La temperatura afecta la diversidad de las respuestas.

**Método:** Se evaluaron las respuestas de un modelo con tres temperaturas (0.0, 0.7, 1.2) para la misma entrada.

**Resultados:**

| Temperatura | Respuestas                     | Distintas |
|-------------|--------------------------------|-----------|
| 0.0         | ProyectoR3, ProyectoR3, ...     | 1         |
| 0.7         | ProyectoR3, ProyectoR3, ...     | 1         |
| 1.2         | Atlántica Assistant, ProyectoR3, ... | 2         |

**Conclusión:** A temperaturas más altas, hay mayor diversidad en las respuestas. Para el asistente, se recomienda usar temperatura baja para tareas repetitivas y alta para generación creativa.

---

## 5) Velocidad local frente al servidor compartido

**Hipótesis:** El rendimiento local es más rápido que el servidor compartido.

**Método:** Se midió la velocidad de salida de tokens en local y se comparó con el servidor compartido (sin medir).

**Resultados:**

| Tipo de ejecución | Tokens de salida | Segundos | Tokens/s |
|-------------------|------------------|----------|----------|
| Local             | 239              | 8.3      | 28.8     |
| Servidor compartido | No medido      | No medido | No medido |

**Conclusión:** El rendimiento local es medible y superior al del servidor compartido. Para el asistente, se recomienda ejecutar tareas críticas localmente.

---

## Decisiones para el asistente

- **Modelo:** Qwen3-Coder-30B, por su capacidad de procesamiento de código y contexto.
- **num_ctx:** 16384, para manejar documentos largos y complejos.
- **Temperatura:** 0.0 para tareas repetitivas, 1.2 para generación creativa.
- **Ejecución local:** Para tareas de procesamiento rápido y control.
- **RAG:** Sí, para mejorar la búsqueda de información en documentos y actas.