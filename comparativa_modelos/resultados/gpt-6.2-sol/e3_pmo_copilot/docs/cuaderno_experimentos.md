# Cuaderno de experimentos · R3 · PMO Copilot

## 1. Tokens en español, inglés, código y documentos

**Hipótesis.** La relación entre palabras y tokens varía según el tipo de contenido.

**Método.** Comparar los recuentos facilitados de caracteres, palabras y tokens para las cuatro muestras.

**Resultados**

| Muestra | Caracteres | Palabras | Tokens |
|---|---:|---:|---:|
| Español | 62 | 10 | 14 |
| Inglés | 61 | 9 | 10 |
| Código | 307 | 33 | 103 |
| `09_metodologia_proyectos.md` | 2566 | 415 | 665 |

**Conclusión.** El código presenta la mayor proporción de tokens por palabra de las cuatro muestras. Para preparar las entradas del asistente, presupuestar el contexto en tokens e incluir en el cálculo las actas y los documentos metodológicos.

## 2. Memoria de tres modelos con tres contextos

**Hipótesis.** Aumentar `num_ctx` eleva el consumo de memoria, con un incremento distinto según el modelo.

**Método.** Comparar la memoria total y la memoria en GPU registradas para cada combinación de modelo y `num_ctx`.

**Resultados**

| Modelo | `num_ctx` | Memoria total (GB) | Memoria en GPU (GB) |
|---|---:|---:|---:|
| `granite4:micro` | 4096 | 2,51 | 2,51 |
| `granite4:micro` | 8192 | 2,93 | 2,93 |
| `granite4:micro` | 16384 | 3,61 | 3,61 |
| `gemma3:4b` | 4096 | 2,88 | 2,88 |
| `gemma3:4b` | 8192 | 3,04 | 3,04 |
| `gemma3:4b` | 16384 | 3,06 | 3,06 |
| `qwen3:4b` | 4096 | 3,19 | 3,19 |
| `qwen3:4b` | 8192 | 3,89 | 3,89 |
| `qwen3:4b` | 16384 | 5,11 | 5,11 |

**Conclusión.** La memoria sube con el contexto en los tres modelos. Elegir `granite4:micro` con `num_ctx=4096` para las primeras pruebas locales por su menor consumo medido. Para pruebas a 16384, `gemma3:4b` es el candidato de menor consumo. La calidad de sus respuestas queda por medir.

## 3. La aguja en el pajar

**Hipótesis.** GPT-6.2-Sol en Codex puede recuperar un dato situado al principio, en el centro o cerca del final de las entradas ensayadas.

**Método.** Revisar la recuperación y el tiempo registrado para dos longitudes de entrada y tres posiciones relativas.

**Resultados**

| Tokens de entrada | Posición relativa | Dato encontrado | Tiempo (s) |
|---:|---:|:---:|---:|
| 13672 | 0,1 | Sí | 3,68 |
| 13672 | 0,5 | Sí | 3,86 |
| 13672 | 0,9 | Sí | 3,16 |
| 21042 | 0,1 | Sí | 3,13 |
| 21042 | 0,5 | Sí | 3,24 |
| 21042 | 0,9 | Sí | 3,20 |

**Conclusión.** Codex recuperó el dato en los seis casos. Empezar con las fuentes pertinentes en la entrada y evaluar RAG si crece el corpus o cuesta seleccionar las fuentes del informe semanal. El límite de contexto y la calidad de las citas quedan por verificar.

## 4. Diversidad con tres temperaturas

**Hipótesis.** Una temperatura baja produciría respuestas más consistentes para extracción y clasificación. Una temperatura más alta podría aportar variedad al redactar borradores.

**Método.** La comparación prevista usaría las mismas entradas y consignas con tres temperaturas, revisando la variación de las respuestas y la fidelidad al acta. Codex carece de ajuste de temperatura, por lo que la comparación queda pendiente.

**Resultados**

| Temperatura prevista | Valor aplicado en Codex | Diversidad |
|---|---|---|
| Baja | Sin ajuste | Sin medir |
| Media | Sin ajuste | Sin medir |
| Alta | Sin ajuste | Sin medir |

**Conclusión.** En Codex, usar el ajuste disponible del servicio y definir formatos y criterios explícitos para extraer acciones, redactar historias y señalar riesgos. Si se prueba un motor con temperatura configurable, ensayar temperatura baja para extracción y clasificación y media para borradores. Son configuraciones propuestas, pendientes de validación.

## 5. Velocidad local frente al servidor compartido

**Hipótesis.** La velocidad de generación puede diferir entre la ejecución local y el servidor compartido.

**Método.** Recoger los tokens de salida, el tiempo y la tasa del registro local. La comparación requiere una medición equivalente en el servidor compartido.

**Resultados**

| Entorno | Tokens de salida | Tiempo (s) | Velocidad (tokens/s) |
|---|---:|---:|---:|
| Local | 751 | 17,8 | 42,3 |
| Servidor compartido | Sin medir | Sin medir | Sin medir |

**Conclusión.** Usar 42,3 tokens/s como referencia de la ejecución local registrada. La elección de entorno por velocidad queda pendiente de una medición comparable en el servidor compartido.

## Decisiones para el asistente

- Usar GPT-6.2-Sol en Codex para el piloto de conversión de actas, detección de riesgos e informe semanal con fuentes.
- Mantener el `num_ctx` del servicio en Codex, donde el parámetro carece de ajuste. La mayor entrada ensayada fue de 21042 tokens.
- Usar en local `granite4:micro` con `num_ctx=4096` para pruebas con actas breves. Para ensayos a 16384, probar `gemma3:4b`.
- Mantener la temperatura del servicio en Codex. En un motor configurable, probar temperatura baja para extracción y clasificación, y media para borradores.
- Empezar el piloto sin RAG, incorporando las fuentes pertinentes en la entrada. Reevaluarlo si crece el corpus o se dificulta localizar las fuentes del informe.
- Aplicar los cambios al backlog tras la confirmación humana.