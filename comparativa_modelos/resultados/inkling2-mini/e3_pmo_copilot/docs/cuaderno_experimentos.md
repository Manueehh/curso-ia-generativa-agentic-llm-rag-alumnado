# Cuaderno de experimentos — Atlántica Logística

## Experimento 1 — Tokens en español, inglés, código y documentos

**Hipótesis:** El español y el inglés consumen tokens similares por palabra, mientras que el código y los documentos técnicos consumen más tokens por unidad de texto.

**Método:** Comparación de los datos de tokens del material (texto, caracteres, palabras y tokens).

**Resultados:**

| Texto | Caracteres | Palabras | Tokens |
|---|---|---|---|
| Español | 62 | 10 | 16 |
| Inglés | 61 | 9 | 14 |
| Código | 307 | 33 | 131 |
| 09_metodologia_proyectos.md | 25 566 | 415 | 732 |

**Conclusión:** El código y los documentos técnicos son mucho más densos en tokens por palabra (≈4,0 y ≈1,8 tokens/palabra respectivamente) que el español y el inglés (≈1,6 y ≈1,6 tokens/palabra). Para el asistente, los documentos de metodología deben tratarse como entradas pesadas en tokens; conviene no cargarlos completos si no es necesario.

## Experimento 2 — Memoria de tres modelos con tres contextos

**Hipótesis:** La memoria total y en GPU crece con el tamaño del contexto (num_ctx).

**Método:** Comparación de la memoria total y en GPU para granite4:micro, gemma3:4b y qwen3:4b a 8 192, 16 384 y 40 96 tokens.

**Resultados:**

| Modelo | num_ctx | Memoria total (GB) | En GPU (GB) |
|---|---|---|---|
| granite4:micro | 40 96 | 2,51 | 2,51 |
| granite4:micro | 8 192 | 2,93 | 2,93 |
| granite4:micro | 16 384 | 3,61 | 3,61 |
| gemma3:4b | 40 96 | 2,88 | 2,88 |
| gemma3:4b | 8 192 | 3,04 | 3,04 |
| gemma3:4b | 16 384 | 3,06 | 3,06 |
| qwen3:4b | 40 96 | 3,19 | 3,19 |
| qwen3:4b | 8 192 | 3,89 | 3,89 |
| qwen3:4b | 16 384 | 5,11 | 5,11 |

**Conclusión:** granite4:micro es el más ligero (2,51–3,61 GB) y qwen3:4b el más pesado (3,19–5,11 GB). gemma3:4b es estable (2,88–3,06 GB). En todos los casos la memoria en GPU iguala a la total, lo que indica que todo el modelo reside en GPU. Para el asistente, granite4:micro es la opción más frugal en memoria; qwen3:4b consume más, especialmente a 16 384 tokens.

## Experimento 3 — La aguja en el pajar

**Hipótesis:** El modelo encuentra la aguja (dato clave) en posiciones tempranas, medias y tardías del contexto, independientemente del tamaño de entrada.

**Método:** Registro de la posición de la aguja (0,1 / 0,5 / 0,9) y del tiempo de búsqueda para dos tamaños de entrada (34 430 y 11 680 tokens).

**Resultados:**

| Tokens entrada | Posición | Encontrado | Segundos |
|---|---|---|---|
| 34 430 | 0,1 | Sí | 57,79 |
| 34 430 | 0,5 | Sí | 49,12 |
| 34 430 | 0,9 | Sí | 46,79 |
| 11 680 | 0,1 | Sí | 156,76 |
| 11 680 | 0,5 | Sí | 151,71 |
| 11 680 | 0,9 | Sí | 153,40 |

**Conclusión:** La aguja se encuentra en todas las posiciones y tamaños, pero el tiempo de búsqueda es notablemente mayor con 11 680 tokens (≈152–157 s) que con 34 430 tokens (≈47–58 s), lo que sugiere un comportamiento no monótono o dependiente de la configuración. Para el asistente, no se debe asumir que más contexto implica necesariamente mayor latencia; conviene medir con el propio flujo de trabajo.

## Experimento 4 — Diversidad con tres temperaturas

**Hipótesis:** A mayor temperatura, mayor diversidad de respuestas; a temperatura 0, respuestas más consistentes.

**Método:** Cinco respuestas por temperatura (0,0 / 0,7 / 1,2) y conteo de distintas.

**Resultados:**

| Temperatura | Respuestas | Distintas |
|---|---|---|
| 0,0 | BacklogBot, BacklogBot, BacklogBot, BacklogBot, BacklogIA | 2 |
| 0,7 | Copilot PMO, R3 Copilot, Oráculo, Asistente de PMO / Copiloto PMO, BacklogBot | 5 |
| 1,2 | ATLAS / AXIOM, Pulse? no, busco algo claro. Atlántica Logística usa IA generativa y PM, Oráculo de Sprints, Trípode, Pulpito | 5 |

**Conclusión:** A temperatura 0,0 las respuestas son casi idénticas (2 distintas); a 0,7 y 1,2 hay 5 distintas. Para el asistente, temperatura baja (0,0–0,7) para tareas de extracción y redacción fiel; temperatura alta solo para lluvia de ideas.

## Experimento 5 — Velocidad local frente al servidor compartido

**Hipótesis:** La velocidad local es medible y comparable al servidor compartido.

**Método:** Registro de tokens de salida, segundos y tokens/s en local; el servidor compartido no se midió.

**Resultados:**

| Métrica | Local | Servidor compartido |
|---|---|---|
| Tokens salida | 244 | — |
| Segundos | 27,9 | — |
| Tokens/s | 8,7 | — |

**Conclusión:** La velocidad local es 8,7 tokens/s (244 tokens en 27,9 s). El servidor compartido no se midió; no se puede comparar. Para el asistente, la velocidad local es el único dato disponible; no se debe asumir rendimiento del servidor.

## Decisiones para el asistente

- **Modelo:** granite4:micro (más ligero, 2,51–3,61 GB) para tareas de extracción y redacción; qwen3:4b solo si se necesita mayor capacidad y se acepta su mayor consumo de memoria.
- **num_ctx:** 16 384 tokens (contexto de trabajo del material); 8 192 si se prioriza memoria; 40 96 solo si se necesita más contexto y se acepta el coste.
- **Temperatura:** 0,0 para extracción de acciones y redacción fiel; 0,7 para redacción de informes y lluvia de ideas; 1,2 solo para exploración creativa.
- **Local:** Todo el procesamiento de actas, backlog y reportes va en local (8,7 tokens/s medidos); el servidor compartido no está medido y no debe usarse sin validación.
- **RAG:** No se requiere RAG para el material actual (732 tokens de metodología); si el corpus crece, evaluar RAG para no cargar documentos completos.