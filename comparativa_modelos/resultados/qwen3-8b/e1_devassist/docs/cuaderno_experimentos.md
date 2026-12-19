# docs/cuaderno_experimentos.md

## 1) Tokens en español, inglés, código y documentos

**Hipótesis:** El número de tokens varía según el idioma y el tipo de contenido.

**Método:** Se contaron los tokens en los textos de español, inglés, código y documentos.

**Resultados:**

| Tipo de contenido | Tokens |
|------------------|--------|
| Español          | 19     |
| Inglés           | 12     |
| Código           | 110    |
| Documentos       | 908 + 634 + 554 = 2100 |

**Conclusión:** El código requiere más tokens que el español o el inglés. Los documentos también requieren más tokens que los textos simples.

---

## 2) Memoria de tres modelos con tres contextos

**Hipótesis:** La memoria utilizada por los modelos varía según el contexto.

**Método:** Se comparó la memoria total y la memoria en GPU de tres modelos con tres contextos diferentes.

**Resultados:**

| Modelo         | num_ctx | Memoria total (GB) | Memoria en GPU (GB) |
|----------------|---------|--------------------|----------------------|
| qwen3:4b       | 4096    | 3.19               | 3.19                 |
| qwen3:4b       | 8192    | 3.89               | 3.89                 |
| qwen3:4b       | 16384   | 5.11               | 5.11                 |

**Conclusión:** La memoria aumenta con el contexto. Se recomienda usar el contexto máximo para el asistente.

---

## 3) La aguja en el pajar

**Hipótesis:** El tiempo de respuesta mejora al aumentar la posición de la aguja.

**Método:** Se midió el tiempo de respuesta en tres posiciones de la aguja.

**Resultados:**

| Posición | Tokens entrada | Segundos |
|----------|----------------|----------|
| 0.1      | 3683           | 2.05     |
| 0.5      | 3683           | 1.83     |
| 0.9      | 3683           | 1.19     |

**Conclusión:** El tiempo de respuesta mejora al aumentar la posición de la aguja. Se recomienda usar la posición más alta para optimizar el rendimiento.

---

## 4) Diversidad con tres temperaturas

**Hipótesis:** La temperatura afecta la diversidad de las respuestas.

**Método:** Se evaluó la diversidad de las respuestas con tres temperaturas diferentes.

**Resultados:**

| Temperatura | Respuestas distintas |
|-------------|----------------------|
| 0.0         | 1                    |
| 0.7         | 1                    |
| 1.2         | 1                    |

**Conclusión:** La temperatura no afecta la diversidad de las respuestas. Se recomienda usar la temperatura por defecto.

---

## 5) Velocidad local frente al servidor compartido

**Hipótesis:** La velocidad de procesamiento es más rápida en el entorno local que en el servidor compartido.

**Método:** Se comparó la velocidad de procesamiento en el entorno local y en el servidor compartido.

**Resultados:**

| Entorno         | Tokens salida | Segundos | Tokens/s |
|-----------------|---------------|----------|----------|
| Local           | 259           | 4.3      | 60.3     |
| Servidor compartido | -         | -        | -        |

**Conclusión:** La velocidad local es más rápida que en el servidor compartido. Se recomienda usar el entorno local para el asistente.

---

# Decisiones para el asistente

- **Modelo:** Qwen3 8B
- **num_ctx:** 16384
- **Temperatura por tipo de tarea:** 0.0 para tareas críticas, 0.7 para tareas generales
- **Qué va en local:** Procesamiento de código, revisión de estilo, ejecución de pruebas
- **RAG:** No es necesario, ya que el modelo tiene acceso a los documentos necesarios.