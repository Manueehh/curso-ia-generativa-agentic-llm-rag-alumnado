# Cuaderno de experimentos — R1 · DevAssist

## Experimento 1: Tokens en español, inglés, código y documentos

**Hipótesis:** El español y el inglés tienen un coste de tokens similar, mientras que el código y los documentos técnicos consumen más tokens por unidad de texto.

**Método:** Conteo de tokens sobre los textos del material (español, inglés, código, y los tres documentos de referencia).

**Resultados:**

| Texto | Caracteres | Palabras | Tokens |
|---|---|---|---|
| Español | 62 | 10 | 16 |
| Inglés | 61 | 9 | 14 |
| Código | 307 | 33 | 131 |
| 04_guia_estilo_python.md | 30 061 | 456 | 944 |
| 05_arquitectura_referencia.md | 23 325 | 352 | 613 |
| 08_procedimiento_gestion_cambios.md | 18 891 | 320 | 515 |

**Conclusión:** El español (16 tokens) y el inglés (14 tokens) tienen un coste muy similar por texto corto. El código (131 tokens) y los documentos técnicos (515–944 tokens) consumen mucho más por unidad de texto. Para el asistente, las consultas sobre la guía y la arquitectura deben presupuestarse con un coste de tokens alto; conviene resumir o acotar el contexto antes de enviarlo.

## Experimento 2: Memoria de tres modelos con tres contextos

**Hipótesis:** A mayor `num_ctx`, mayor memoria total y en GPU.

**Método:** Lectura de la memoria total y en GPU para `granite4:micro`, `gemma3:4b` y `qwen3:4b` a `num_ctx` 8 192, 16 384 y 40 96.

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

**Conclusión:** La memoria no crece de forma monótona con `num_ctx`: `granite4:micro` y `gemma3:4b` muestran valores similares o incluso menores a 40 96 que a 8 192. `qwen3:4b` sí crece con el contexto (3,19 → 5,11 GB). Para el asistente, `granite4:micro` es el más ligero (2,51–3,61 GB) y `qwen3:4b` el más exigente (3,19–5,11 GB).

## Experimento 3: La aguja en el pajar

**Hipótesis:** El modelo encuentra la aguja independientemente de la posición (inicio, centro, final) y del tamaño de entrada.

**Método:** Búsqueda de una aguja en entradas de 11 680 y 34 30 tokens, en posiciones 0,1 / 0,5 / 0,9.

**Resultados:**

| Tokens entrada | Posición | Encontrado | Segundos |
|---|---|---|---|
| 34 30 | 0,1 | sí | 55,8 |
| 34 30 | 0,5 | sí | 41,14 |
| 34 30 | 0,9 | sí | 41,19 |
| 11 680 | 0,1 | sí | 157,41 |
| 11 680 | 0,5 | sí | 154,52 |
| 11 680 | 0,9 | sí | 153,19 |

**Conclusión:** La aguja se encuentra en todos los casos, independientemente de la posición. El tiempo de respuesta es mayor en la entrada de 11 680 tokens (~153–157 s) que en la de 34 30 tokens (~41–56 s), lo que sugiere que el coste de latencia no depende de la posición sino del tamaño de entrada. Para el asistente, conviene acotar el contexto a lo estrictamente necesario.

## Experimento 4: Diversidad con tres temperaturas

**Hipótesis:** A mayor temperatura, mayor diversidad de respuestas.

**Método:** Cinco respuestas por temperatura (0,0 / 0,7 / 1,2) sobre la misma pregunta.

**Resultados:**

| Temperatura | Respuestas | Distintas |
|---|---|---|
| 0,0 | DevAssist ×5 | 1 |
| 0,7 | DevAssist ×5 | 1 |
| 1,2 | DevAssist ×3, R1 · DevAssist, R1 DevAssist | 3 |

**Conclusión:** A 0,0 y 0,7 la respuesta es idéntica; a 1,2 aparecen variantes. Para el asistente, la temperatura 0,0–0,7 es adecuada para tareas de precisión (revisión de estilo, cálculo de tarifas); 1,2 solo para tareas creativas o de exploración.

## Experimento 5: Velocidad local frente al servidor compartido

**Hipótesis:** La velocidad local es medible y comparable al servidor compartido.

**Método:** Medición de tokens de salida por segundo en local; el servidor compartido no se midió.

**Resultados:**

| Métrica | Local | Servidor compartido |
|---|---|---|
| Tokens de salida | 286 | — |
| Segundos | 31,7 | — |
| Tokens/s | 9,0 | sin medir |

**Conclusión:** La velocidad local es de 9,0 tokens/s (286 tokens en 31,7 s). El servidor compartido no está medido; no se puede comparar. Para el asistente, la velocidad local es aceptable para tareas cortas, pero no se debe asumir que el servidor compartido sea más rápido o más lento.

---

## Decisiones para el asistente

- **Modelo:** `granite4:micro` (más ligero, 2,51–3,61 GB) para tareas de precisión; `qwen3:4b` solo si se necesita más capacidad y se acepta su coste de memoria (hasta 5,11 GB).
- **num_ctx:** 16 384 como valor por defecto (memoria 3,61 GB en granite4:micro); evitar 40 96 si no se necesita, ya que no aporta mejora de memoria y puede no ser necesario.
- **Temperatura:** 0,0–0,7 para revisión de estilo, cálculo de tarifas y respuestas factuales; 1,2 solo para tareas creativas o de exploración.
- **Local vs. servidor:** Ejecutar en local (9,0 tokens/s medidos); el servidor compartido no está medido y no debe asumirse como alternativa.
- **RAG:** No se dispone de datos de RAG en el material; no se puede afirmar si hace falta. Se recomienda evaluar si la guía y la arquitectura de referencia caben en el contexto (944 + 613 tokens) antes de recurrir a RAG.
- **Contexto:** Acotar el contexto a lo estrictamente necesario; el tiempo de respuesta crece con el tamaño de entrada (153–157 s a 11 680 tokens vs. 41–56 s a 34 30 tokens).
- **No inventar:** Lo no medido (servidor compartido, RAG) se indica como tal.