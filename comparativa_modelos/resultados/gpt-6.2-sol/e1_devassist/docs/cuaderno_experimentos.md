# Cuaderno de experimentos de R1 · DevAssist

## 1. Tokens en español, inglés, código y documentos

**Hipótesis.** La relación entre palabras y tokens varía según el tipo de contenido.

**Método.** Comparar los recuentos de caracteres, palabras y tokens de las seis muestras facilitadas para GPT-6.2-Sol en Codex.

**Resultados**

| Muestra | Caracteres | Palabras | Tokens |
|---|---:|---:|---:|
| Español | 62 | 10 | 14 |
| Inglés | 61 | 9 | 10 |
| Código | 307 | 33 | 103 |
| `04_guia_estilo_python.md` | 3 061 | 456 | 820 |
| `05_arquitectura_referencia.md` | 2 325 | 352 | 556 |
| `08_procedimiento_gestion_cambios.md` | 1 891 | 320 | 469 |

**Conclusión.** El código presenta la mayor relación entre tokens y palabras de las muestras. Para preparar el contexto del asistente, usar el recuento en tokens de los documentos y del código que se vaya a incluir.

## 2. Memoria de tres modelos con tres contextos

**Hipótesis.** Aumentar `num_ctx` eleva el consumo de memoria, con un incremento distinto según el modelo.

**Método.** Comparar la memoria total y la memoria en GPU de los tres modelos locales con `num_ctx` de 4 096, 8 192 y 16 384.

**Resultados**

| Modelo | `num_ctx` | Memoria total (GB) | Memoria en GPU (GB) |
|---|---:|---:|---:|
| `granite4:micro` | 4 096 | 2,51 | 2,51 |
| `granite4:micro` | 8 192 | 2,93 | 2,93 |
| `granite4:micro` | 16 384 | 3,61 | 3,61 |
| `gemma3:4b` | 4 096 | 2,88 | 2,88 |
| `gemma3:4b` | 8 192 | 3,04 | 3,04 |
| `gemma3:4b` | 16 384 | 3,06 | 3,06 |
| `qwen3:4b` | 4 096 | 3,19 | 3,19 |
| `qwen3:4b` | 8 192 | 3,89 | 3,89 |
| `qwen3:4b` | 16 384 | 5,11 | 5,11 |

**Conclusión.** La memoria aumenta en los tres modelos. A 16 384 tokens, `gemma3:4b` tiene el menor consumo registrado y queda como candidato local para ese contexto si el criterio es la memoria. La calidad de respuesta de los modelos locales queda sin medir.

## 3. La aguja en el pajar

**Hipótesis.** GPT-6.2-Sol puede recuperar un dato insertado al principio, en el centro o cerca del final de las dos entradas ensayadas.

**Método.** Buscar el dato en entradas de 13 672 y 21 042 tokens, con inserciones al 10 %, 50 % y 90 %. Registrar si se encontró y el tiempo de respuesta.

**Resultados**

| Tokens de entrada | Posición | Encontrado | Tiempo (s) |
|---:|---:|:---:|---:|
| 13 672 | 10 % | Sí | 3,06 |
| 13 672 | 50 % | Sí | 2,80 |
| 13 672 | 90 % | Sí | 3,04 |
| 21 042 | 10 % | Sí | 3,24 |
| 21 042 | 50 % | Sí | 2,82 |
| 21 042 | 90 % | Sí | 2,93 |

**Conclusión.** El dato se recuperó en los seis casos. Para el alcance inicial, incorporar directamente al contexto los documentos pertinentes y dejar RAG fuera de la primera versión. La prueba cubre la recuperación de un dato puntual.

## 4. Diversidad con tres temperaturas

**Hipótesis.** Una temperatura más alta puede aumentar la variedad de las respuestas a una misma petición.

**Método.** La comparación prevista consiste en repetir la misma petición varias veces a temperatura baja, media y alta, y comparar la variedad de las respuestas. Codex no permite ajustar la temperatura, por lo que la comparación quedó sin medir.

**Resultados**

| Nivel previsto | Temperatura aplicada | Diversidad |
|---|---|---|
| Baja | Sin ajustar | Sin medir |
| Media | Sin ajustar | Sin medir |
| Alta | Sin ajustar | Sin medir |

**Conclusión.** Usar la configuración de Codex en todas las tareas. Para consultas y revisiones, pedir respuestas sustentadas en la guía o la arquitectura. Para propuestas de pruebas, pedir casos variados mediante la instrucción.

## 5. Velocidad local frente al servidor compartido

**Hipótesis.** La tasa de generación puede diferir entre la ejecución local y el servidor compartido.

**Método.** Comparar los tokens de salida por segundo de ambos entornos cuando haya una medición equivalente. El material solo aporta una medición local y deja sin identificar el modelo usado en ella.

**Resultados**

| Entorno | Tokens de salida | Tiempo (s) | Velocidad (tokens/s) |
|---|---:|---:|---:|
| Local | 265 | 8,3 | 32,0 |
| Servidor compartido | Sin medir | Sin medir | Sin medir |

**Conclusión.** La referencia local es de 32,0 tokens/s. La diferencia de velocidad entre entornos queda sin medir, así que la asignación inicial se basa en el tipo de tarea.

## Decisiones para el asistente

- Usar GPT-6.2-Sol en Codex para consultas sobre la guía y la arquitectura, revisión de código y propuestas de pruebas unitarias.
- Mantener `num_ctx` tal como lo gestiona Codex, donde no es ajustable.
- Usar la temperatura de Codex para las consultas y revisiones, y pedir que las respuestas se apoyen en los documentos pertinentes.
- Usar la misma configuración para proponer pruebas y pedir explícitamente variedad de casos.
- Ejecutar en local la lectura del repositorio en solo lectura, la comprobación de estilo, las pruebas en un directorio aislado y el cálculo de tarifas con el código actual.
- Considerar `gemma3:4b` con `num_ctx` de 16 384 si se evalúa un modelo local con ese contexto y se prioriza el consumo de memoria.
- Empezar sin RAG, incorporando los documentos pertinentes al contexto de cada consulta.