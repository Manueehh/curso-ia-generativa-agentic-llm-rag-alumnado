# Cuaderno de experimentos · R2 InfraPilot

## 1. Tokens en español, inglés, código y documentos

**Hipótesis.** El número de palabras por sí solo no permite estimar el presupuesto de tokens de una petición con texto, código y documentación.

**Método.** Comparar los recuentos de caracteres, palabras y tokens de las seis muestras medidas con GPT-6.2-Sol en Codex.

**Resultados**

| Muestra | Caracteres | Palabras | Tokens |
|---|---:|---:|---:|
| Español | 62 | 10 | 14 |
| Inglés | 61 | 9 | 10 |
| Código | 307 | 33 | 103 |
| `06_politica_infraestructura_cloud.md` | 2874 | 459 | 792 |
| `07_catalogo_modulos_terraform.md` | 3118 | 548 | 977 |
| `08_procedimiento_gestion_cambios.md` | 1891 | 320 | 469 |

**Conclusión.** La muestra de código consume más tokens por palabra que las dos muestras de prosa. Los tres documentos suman 2238 tokens. Para InfraPilot, presupuestar las entradas en tokens e incluir en el cálculo el código, la documentación y la petición.

## 2. Memoria de tres modelos con tres contextos

**Hipótesis.** Aumentar `num_ctx` eleva el consumo de memoria, con un incremento distinto según el modelo.

**Método.** Comparar la memoria total y la residente en GPU para cada combinación de modelo y `num_ctx`.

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

**Conclusión.** Usar `granite4:micro` con `num_ctx=4096` como punto de partida para tareas locales breves, por su menor consumo entre las combinaciones medidas. Si una tarea local requiere 16384 tokens, `gemma3:4b` es el candidato de menor consumo a ese tamaño. La selección por memoria queda pendiente de una evaluación de calidad.

## 3. La aguja en el pajar

**Hipótesis.** GPT-6.2-Sol puede recuperar un dato concreto aun cuando cambien la longitud de la entrada y la posición del dato.

**Método.** Buscar el dato en entradas de 13672 y 21042 tokens, con posiciones relativas de 0,1, 0,5 y 0,9. Registrar el acierto y el tiempo de cada prueba.

**Resultados**

| Tokens de entrada | Posición relativa | Encontrado | Tiempo (s) |
|---:|---:|---|---:|
| 13672 | 0,1 | Sí | 3,37 |
| 13672 | 0,5 | Sí | 3,52 |
| 13672 | 0,9 | Sí | 2,80 |
| 21042 | 0,1 | Sí | 2,84 |
| 21042 | 0,5 | Sí | 4,20 |
| 21042 | 0,9 | Sí | 2,92 |

**Conclusión.** El modelo encontró el dato en los seis ensayos. Incluir directamente la política, el catálogo y el procedimiento en el contexto de InfraPilot. La prueba mide la recuperación de un dato. La aplicación conjunta de las reglas queda por evaluar.

## 4. Diversidad con tres temperaturas

**Hipótesis.** Una temperatura baja favorecería respuestas más consistentes para validar políticas y generar Terraform. Una temperatura alta podría aumentar la variedad al proponer opciones del catálogo.

**Método.** El ensayo previsto compara temperaturas baja, media y alta con las mismas entradas y varias ejecuciones por nivel. Codex no permite ajustar la temperatura, por lo que la comparación quedó sin medir.

**Resultados**

| Temperatura prevista | Ajuste en Codex | Diversidad |
|---|---|---|
| Baja | No disponible | Sin medir |
| Media | No disponible | Sin medir |
| Alta | No disponible | Sin medir |

**Conclusión.** Mantener la temperatura del servicio para todas las tareas en Codex. Estructurar las salidas de validación y generación de Terraform y comprobarlas contra la política y el catálogo. Cualquier ajuste de temperatura por tarea queda pendiente de un ensayo en un motor que permita configurarla.

## 5. Velocidad local frente al servidor compartido

**Hipótesis.** La velocidad de salida puede variar entre la ejecución local y el servidor compartido.

**Método.** Comparar el número de tokens de salida, el tiempo y los tokens por segundo para una misma tarea. El material solo aporta el registro etiquetado como local.

**Resultados**

| Entorno | Tokens de salida | Tiempo (s) | Tokens/s |
|---|---:|---:|---:|
| Local | 265 | 9,0 | 29,5 |
| Servidor compartido | Sin medir | Sin medir | Sin medir |

**Conclusión.** Tomar 29,5 tokens/s como referencia de la ejecución registrada. El material identifica GPT-6.2-Sol como servicio en la nube y no especifica qué modelo produjo el registro local. Mantener el reparto de tareas como decisión provisional hasta medir ambos entornos con la misma tarea.

## Decisiones para el asistente

- Usar GPT-6.2-Sol en Codex para proponer recursos, validar la política, estimar costes, generar Terraform y preparar el registro de cambio para aprobación humana.
- Mantener el contexto gestionado por Codex, donde `num_ctx` no es ajustable.
- Probar `granite4:micro` con `num_ctx=4096` en local para extraer campos de la petición y detectar datos faltantes.
- Considerar `gemma3:4b` con `num_ctx=16384` si una tarea local requiere ese contexto y el modelo supera la evaluación de calidad.
- Usar la temperatura del servicio en Codex tanto para proponer opciones como para validar, estimar costes y generar Terraform. Los ajustes por tarea quedan sin medir.
- Empezar sin RAG con los tres documentos en el contexto. Reevaluarlo si crece el corpus o aparecen fallos de recuperación.
- Registrar la solicitud para aprobación humana. InfraPilot nunca aplica cambios.