# Cuaderno de experimentos

## 1) Tokens en español, inglés, código y documentos

**Hipótesis:** El mismo contenido en español y en inglés consume tokens similares, mientras que el código y los documentos técnicos consumen más tokens por palabra.

**Método:** Conteo de tokens sobre los textos del material facilitado (español, inglés, código, `06_politica_infraestructura_cloud.md`, `07_catalogo_modulos_terraform.md`, `08_procedimiento_gestion_cambios.md`).

**Resultados:**

| Texto | Caracteres | Palabras | Tokens |
|---|---|---|---|
| Español | 62 | 10 | 16 |
| Inglés | 61 | 9 | 14 |
| Código | 307 | 33 | 131 |
| 06_politica_infraestructura_cloud.md | 28.874 | 459 | 896 |
| 07_catalogo_modulos_terraform.md | 3.118 | 548 | 10.084 |
| 08_procedimiento_gestion_cambios.md | 18.891 | 320 | 515 |

**Conclusión:** El español y el inglés consumen tokens parecidos (16 vs. 14), pero el código y los documentos técnicos consumen muchos más tokens por palabra. Para el asistente, conviene presupuestar tokens por documento y no por palabra, y no asumir que el español es más barato que el inglés.

## 2) Memoria de tres modelos con tres contextos

**Hipótesis:** Aumentar `num_ctx` aumenta la memoria total y en GPU.

**Método:** Lectura de la tabla de memoria del material para `granite4:micro`, `gemma3:4b` y `qwen3:4b` con `num_ctx` 8.192, 16.384 y 40.096.

**Resultados:**

| Modelo | num_ctx | Memoria total (GB) | En GPU (GB) |
|---|---|---|---|
| granite4:micro | 40.096 | 2,51 | 2,51 |
| granite4:micro | 8.192 | 2,93 | 2,93 |
| granite4:micro | 16.384 | 3,61 | 3,61 |
| gemma3:4b | 40.096 | 2,88 | 2,88 |
| gemma3:4b | 8.192 | 3,04 | 3,04 |
| gemma3:4b | 16.384 | 3,06 | 3,06 |
| qwen3:4b | 40.096 | 3,19 | 3,19 |
| qwen3:4b | 8.192 | 3,89 | 3,89 |
| qwen3:4b | 16.384 | 5,11 | 5,11 |

**Conclusión:** La memoria no crece de forma monótona con `num_ctx`: en `granite4:micro` y `gemma3:4b`, el contexto 40.096 usa menos memoria que 8.192/16.384, mientras que en `qwen3:4b` el contexto 16.384 usa más memoria que 8.192 y 40.096. No se puede generalizar una regla simple; hay que medir por modelo y contexto. Para el asistente, la elección de `num_ctx` debe basarse en la memoria real medida, no en una regla fija.

## 3) La aguja en el pajar

**Hipótesis:** El modelo encuentra la aguja en el pajar independientemente de la posición (inicio, medio, final) y del tamaño del contexto.

**Método:** Lectura de los resultados de la aguja en el pajar del material: 34.430 tokens y 11.680 tokens, en posiciones 0,1, 0,5 y 0,9.

**Resultados:**

| Tokens entrada | Posición | Encontrado | Segundos |
|---|---|---|---|
| 34.430 | 0,1 | Sí | 54,43 |
| 34.430 | 0,5 | Sí | 39,90 |
| 34.430 | 0,9 | Sí | 39,21 |
| 11.680 | 0,1 | Sí | 154,77 |
| 11.680 | 0,5 | Sí | 155,99 |
| 11.680 | 0,9 | Sí | 155,75 |

**Conclusión:** La aguja se encuentra en todas las posiciones y tamaños probados, pero el tiempo de respuesta es muy distinto: con 34.430 tokens tarda ~39–54 s, mientras que con 11.680 tokens tarda ~155 s. Esto sugiere que el tamaño del contexto no es el único factor; el tiempo no mejora linealmente con menos tokens. Para el asistente, no se debe asumir que un contexto más pequeño es más rápido; hay que medir el tiempo real por caso.

## 4) Diversidad con tres temperaturas

**Hipótesis:** Aumentar la temperatura aumenta la diversidad de las respuestas.

**Método:** Lectura de las respuestas a temperatura 0,0, 0,7 y 1,2.

**Resultados:**

| Temperatura | Respuestas | Distintas |
|---|---|---|
| 0,0 | InfraPilot (5 veces) | 1 |
| 0,7 | InfraPilot (5 veces) | 1 |
| 1,2 | InfraPilot (4 veces), Asistente InfraPilot (1 vez) | 2 |

**Conclusión:** A temperatura 0,0 y 0,7 las respuestas son idénticas; a 1,2 aparece una variación. Para el asistente, la temperatura 0,0 o 0,7 es adecuada para tareas deterministas (validación de política, generación de Terraform), mientras que 1,2 introduce variabilidad innecesaria.

## 5) Velocidad local frente al servidor compartido

**Hipótesis:** La velocidad local es mayor que la del servidor compartido.

**Método:** Lectura de la velocidad local y del servidor compartido del material.

**Resultados:**

| Métrica | Local | Servidor compartido |
|---|---|---|
| Tokens salida | 219 | — |
| Segundos | 26,0 | — |
| Tokens/s | 8,4 | sin medir |

**Conclusión:** La velocidad local es 8,4 tokens/s (219 tokens en 26,0 s). La velocidad del servidor compartido no está medida; no se puede comparar. Para el asistente, la velocidad local es la única referencia disponible; no se debe asumir que el servidor compartido es más rápido o más lento.

## Decisiones para el asistente

- Modelo: `granite4:micro` o `gemma3:4b` (memoria más baja y estable en los contextos probados).
- `num_ctx`: 16.384 como punto de partida, pero validar memoria real por modelo.
- Temperatura: 0,0 o 0,7 para tareas deterministas (validación, Terraform); 1,2 solo si se necesita diversidad.
- Local: usar local para tareas que requieren privacidad o control (validación de política, generación de Terraform).
- RAG: no se ha medido; no se debe asumir que es necesario. Si se usa, debe validarse con datos reales.
- Velocidad: local es 8,4 tokens/s; servidor compartido no medido.
- Memoria: no asumir que más contexto = más memoria; medir por modelo y contexto.
- Aguja en el pajar: no asumir que un contexto más pequeño es más rápido; medir tiempo real.
- Diversidad: no usar temperatura 1,2 para tareas deterministas.
- No inventar mediciones: lo no medido se indica como tal.