# Cuaderno de Experimentos - Atlántica Logística

## Experimento 1: Eficiencia de Tokens por Idioma y Tipo

**Hipótesis:** El código fuente y los documentos técnicos generan una mayor densidad de tokens por palabra en comparación con el texto natural en español o inglés, afectando la capacidad de contexto efectiva.

**Método:** Se analizaron las métricas de tokenización proporcionadas para cuatro categorías: Español, Inglés, Código y dos documentos específicos (`04_guia_estilo_python.md`, `05_arquitectura_referencia.md`). Se calculó la relación tokens/palabras para identificar la eficiencia.

**Resultados:**

| Categoría | Texto | Palabras | Tokens | Ratio (Tok/Pal) |
| :--- | :--- | :--- | :--- | :--- |
| Español | Español | 10 | 15 | 1.50 |
| Inglés | Inglés | 9 | 12 | 1.33 |
| Código | Código | 33 | 115 | 3.48 |
| Doc 1 | 04_guia_estilo_python.md | 456 | 860 | 1.89 |
| Doc 2 | 05_arquitectura_referencia.md | 352 | 584 | 1.66 |

**Conclusión:** El código tiene una ratio de tokens por palabra significativamente más alta (3.48) que el texto natural (~1.5). Esto reduce drásticamente el número de palabras que caben en un contexto fijo. Para el asistente, es crítico gestionar el `num_ctx` considerando que las interacciones con código consumirán el contexto mucho más rápido que las consultas de texto natural.

---

## Experimento 2: Consumo de Memoria por Modelo y Contexto

**Hipótesis:** El consumo de memoria VRAM aumenta linealmente con el tamaño del contexto (`num_ctx`) y varía significativamente entre modelos, requiriendo ajustes dinámicos según la GPU disponible (RTX 3060 12 GB).

**Método:** Se registró el uso de memoria total y en GPU para tres modelos (`granite4:micro`, `gemma3:4b`, `qwen3:4b`) en tres tamaños de contexto (4096, 8192, 16384).

**Resultados:**

| Modelo | num_ctx | Memoria Total (GB) | En GPU (GB) |
| :--- | :--- | :--- | :--- |
| granite4:micro | 4096 | 2.51 | 2.51 |
| granite4:micro | 8192 | 2.93 | 2.93 |
| granite4:micro | 16384 | 3.61 | 3.61 |
| gemma3:4b | 4096 | 2.88 | 2.88 |
| gemma3:4b | 8192 | 3.04 | 3.04 |
| gemma3:4b | 16384 | 3.06 | 3.06 |
| qwen3:4b | 4096 | 3.19 | 3.19 |
| qwen3:4b | 8192 | 3.89 | 3.89 |
| qwen3:4b | 16384 | 5.11 | 5.11 |

**Conclusión:** Todos los modelos caben holgadamente en la VRAM de 12 GB incluso en el contexto máximo (16384 tokens), siendo el `qwen3:4b` el más demandante (5.11 GB). No hay cuello de botella de memoria. Se puede usar `num_ctx` alto sin riesgo de OOM, priorizando la precisión sobre la velocidad de carga.

---

## Experimento 3: Búsqueda de Información (Aguja en el Pajar)

**Hipótesis:** La capacidad de recuperar información específica en documentos largos es alta y consistente independientemente de la posición del dato dentro del contexto, siempre que el modelo tenga suficiente capacidad de atención.

**Método:** Se realizó la prueba "needle in a haystack" insertando información clave en tres posiciones (10%, 50%, 90%) del contexto, utilizando dos volúmenes de entrada de tokens (3497 y 12187).

**Resultados:**

| Tokens Entrada | Posición | Encontrado | Tiempo (s) |
| :--- | :--- | :--- | :--- |
| 3497 | 0.1 | Sí | 5.47 |
| 3497 | 0.5 | Sí | 5.29 |
| 3497 | 0.9 | Sí | 5.20 |
| 12187 | 0.1 | Sí | 12.62 |
| 12187 | 0.5 | Sí | 12.59 |
| 12187 | 0.9 | Sí | 12.54 |

**Conclusión:** El modelo recupera la información correctamente en todas las posiciones y volúmenes de tokens. El tiempo de inferencia se duplica al cuadruplicar los tokens de entrada (~5.2s vs ~12.6s), pero la precisión se mantiene al 100%. Para el asistente, esto valida el uso de contextos grandes para revisar guías completas sin perder detalles críticos al final del documento.

---

## Experimento 4: Diversidad de Respuestas según Temperatura

**Hipótesis:** La temperatura controla la creatividad y variabilidad de las respuestas; valores bajos garantizan consistencia factual, mientras que valores altos introducen variabilidad no deseada en tareas técnicas.

**Método:** Se ejecutaron 5 respuestas a la misma pregunta con tres temperaturas distintas (0.0, 0.7, 1.2) y se contó el número de respuestas distintas.

**Resultados:**

| Temperatura | Respuestas Obtenidas | Distintas |
| :--- | :--- | :--- |
| 0.0 | Atlántica, Atlántica, Atlántica, Atlántica, Atlántica | 1 |
| 0.7 | Atlántica, Atlas, Atlántica, Atlas, Atlas | 2 |
| 1.2 | Atlas, Nexo, LogiAI, Atlas, AtlánticaIA | 4 |

**Conclusión:** A temperatura 0.0, la respuesta es determinista y consistente. A 0.7 y 1.2, la variabilidad aumenta significativamente, introduciendo nombres incorrectos o inconsistentes ("Atlas", "Nexo"). Para tareas de revisión de código y consulta de arquitectura, la variabilidad es un error. Se debe fijar la temperatura en 0.0.

---

## Experimento 5: Velocidad de Inferencia Local vs Servidor

**Hipótesis:** La inferencia local ofrece latencia predecible y baja para cargas de trabajo moderadas, mientras que la disponibilidad del servidor compartido no está garantizada ni medida en este entorno.

**Método:** Se midió la velocidad de generación de tokens en el entorno local y se verificó la disponibilidad de mediciones para el servidor compartido.

**Resultados:**

| Entorno | Tokens Salida | Tiempo (s) | Velocidad (tok/s) |
| :--- | :--- | :--- | :--- |
| Local | 257 | 7.8 | 32.9 |
| Servidor Compartido | - | - | sin medir |

**Conclusión:** El entorno local ofrece una velocidad de 32.9 tokens/segundo, suficiente para una interacción fluida. No hay datos para el servidor compartido ("sin medir"), por lo que no se puede comparar ni confiar en él para la planificación de rendimiento. La operación debe depender exclusivamente del entorno local.

---

## Decisiones para el asistente

1.  **Modelo:** Utilizar `qwen3:4b` (o equivalente de la familia Qwen3) por su buen equilibrio de precisión y capacidad de contexto, aunque consume más memoria (5.11 GB en ctx 16k), está dentro del límite de 12 GB.
2.  **num_ctx:** Configurar a **16384** para permitir la carga completa de las guías de estilo y arquitectura en un solo contexto, aprovechando la capacidad de recuperación de información en cualquier posición.
3.  **Temperatura:** Fijar en **0.0** para todas las tareas. La revisión de código y la consulta de normas requieren determinismo absoluto; cualquier variabilidad (como la observada en T=0.7) introduce errores de interpretación.
4.  **Entorno de ejecución:** Operar exclusivamente en **local**. No hay datos de rendimiento para el servidor compartido y la latencia local (32.9 tok/s) es adecuada para la interacción.
5.  **RAG:** No es estrictamente necesario para las guías proporcionadas dado que caben en el contexto de 16k tokens con alta precisión de recuperación. Sin embargo, si se añaden más documentos en el futuro, se deberá evaluar la fragmentación para mantener la eficiencia de tokens.