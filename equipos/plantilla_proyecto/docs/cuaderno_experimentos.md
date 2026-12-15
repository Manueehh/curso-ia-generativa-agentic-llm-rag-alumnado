# Cuaderno de experimentos · R3 · PMO Copilot

Ejecución inicial: 4 de diciembre de 2026, Windows y Ollama 0.40.19. Adenda de memoria: 9 de diciembre de 2026, Ollama 0.40.21. Adenda del servidor compartido (experimento 5): 15 de diciembre de 2026.

## Experimento 1. Tokens en documentos de PMO

- **Hipótesis:** el mismo contenido ocupa distinto número de tokens según el idioma y el tokenizador; el código y las tablas también pueden aumentar la fragmentación.
- **Método:** contamos palabras separadas por espacios y tokens de contenido con `tiktoken` (`o200k_base`). Para cada modelo enviamos el mismo texto a Ollama (`num_ctx=8192`, `num_predict=1`) y anotamos `prompt_eval_count`, que incluye la plantilla de chat del modelo.
- **Muestras:** fragmento basado en el acta del sprint 22, traducción al inglés, código Python de cálculo de avance y tabla de historias.

```text
Español: El sprint 22 avanza con 18 de 34 puntos completados; la caché reduce las peticiones al servicio de mapas un 80 %.
Inglés: Sprint 22 is progressing with 18 of 34 points completed; caching reduces requests to the maps service by 80%.
Código:
def porcentaje(completados: int, comprometidos: int) -> float:
    return round(completados / comprometidos * 100, 1)
Tabla:
| ID | Estado | Puntos |
| FARO-133 | En curso | 8 |
| FARO-134 | En curso | 5 |
```

| Muestra | Palabras | tiktoken | granite4:micro | gemma3:4b | qwen3:4b |
| --- | ---: | ---: | ---: | ---: | ---: |
| Español | 22 | 31 | 63 | 44 | 47 |
| Inglés | 19 | 25 | 56 | 39 | 40 |
| Código | 14 | 32 | 65 | 47 | 47 |
| Tabla | 23 | 32 | 62 | 48 | 46 |

Para estimar el tamaño de los documentos reales del reto, las cuatro actas suman **1.503 tokens tiktoken**, `backlog.json` **1.135**, y juntos **2.638**. Antes de inferir se sustituyó el detalle médico del acta del 24/11 por «Nerea no estará disponible entre el 9 y el 20 de diciembre», de acuerdo con la matriz de riesgos.

- **Conclusión:** español ocupa más tokens por palabra que la muestra inglesa (1,41 frente a 1,32 con `o200k_base`). Las cifras de Ollama no se comparan directamente con tiktoken porque incluyen la plantilla y cada modelo usa su propio tokenizador.
- **Coste orientativo:** con los precios de ejemplo del ejercicio 1 (0,40 €/millón de tokens de entrada y 1,60 €/millón de salida), 2.638 tokens de entrada y una salida supuesta de 400 tokens cuestan **0,0017 € por petición**. A 300 peticiones/día durante 22 días: **11,19 €/mes**. Es una estimación, no una tarifa real.

## Experimento 2. Memoria calculada frente a medida

- **Hipótesis:** el cálculo de pesos más caché KV aproximará la memoria del modelo; el consumo crecerá con el contexto.
- **Método:** los tres modelos requeridos son `granite4:micro` (3,40B), `qwen3:4b` (4,02B) y un modelo de 8B; se conserva `gemma3:4b` como comparación adicional. Los modelos son Q4_K_M (4,8 bits/parámetro). Se obtuvieron parámetros y arquitectura mediante `/api/show`. La estimación aplica `memoria_total_gb` del ejercicio 2: pesos + caché KV, con un margen del 10 %. La medida es `size` de `/api/ps`, después de cargar cada modelo con un prompt corto y el contexto indicado. GiB; entre paréntesis, memoria VRAM.

| Modelo | Parámetros / capas / cabezas KV / dimensión | Contexto | Calculada | Ollama medida |
| --- | --- | ---: | ---: | ---: |
| granite4:micro | 3,40B / 40 / 8 / 64 | 4.096 | 2,43 | 2,58 (1,68) |
| granite4:micro | 3,40B / 40 / 8 / 64 | 8.192 | 2,77 | 2,88 (2,17) |
| granite4:micro | 3,40B / 40 / 8 / 64 | 32.768 | 4,84 | 4,82 (2,13) |
| gemma3:4b | 3,88B / 34 / 4 / 256 | 4.096 | 2,97 | 3,25 (1,50) |
| gemma3:4b | 3,88B / 34 / 4 / 256 | 8.192 | 3,55 | 3,26 (1,44) |
| gemma3:4b | 3,88B / 34 / 4 / 256 | 32.768 | 7,06 | 3,36 (1,41) |
| qwen3:4b | 4,02B / 36 / 8 / 128 | 4.096 | 3,09 | 3,29 (2,18) |
| qwen3:4b | 4,02B / 36 / 8 / 128 | 8.192 | 3,71 | 3,87 (2,14) |
| qwen3:4b | 4,02B / 36 / 8 / 128 | 32.768 | 7,43 | 7,37 (2,14) |
| qwen3:8b | 8,19B / 36 / 8 / 128 | 4.096 | 5,65 | Pendiente¹ |
| qwen3:8b | 8,19B / 36 / 8 / 128 | 8.192 | 6,27 | Pendiente¹ |
| qwen3:8b | 8,19B / 36 / 8 / 128 | 32.768 | 9,98 | Pendiente¹ |

¹ Adenda del 9/12: `qwen3:8b` se descargó y se verificó como Q4_K_M (8.190.735.360 parámetros, 36 capas, 8 cabezas KV y dimensión 128). Las estimaciones usan esos datos, 2 bytes por valor KV y un margen del 10 %. No se pudieron realizar las mediciones reales de memoria: la estimación total del modelo es de 5,65, 6,27 y 9,98 GiB según el contexto, y solo había 2,06 GiB de RAM libre. Como el equipo cuenta con una RTX 3050 Laptop GPU de 4.096 MiB de VRAM y no se podía garantizar memoria suficiente, se evitó cargarlo para no saturar el portátil. El equipo tiene 15,68 GiB de RAM e Intel UHD. Ollama midió la memoria de los modelos anteriores; las tres filas de `qwen3:8b` son solo cálculos.

- **Conclusión:** el consumo medido aumenta con el contexto en Granite y `qwen3:4b`; el cálculo se aproxima bien a 32K en esos modelos. En Gemma, Ollama mide un crecimiento mucho menor que el modelo simplificado de caché KV. Para `qwen3:8b`, el cálculo estima 5,65, 6,27 y 9,98 GiB respectivamente; según la RAM libre estimada por el ejercicio (16−7=9 GiB), 32K no cabría. Esta última comparación es provisional hasta medirlo con Ollama.
- **Decisión:** para el corpus actual, usar `granite4:micro` con `num_ctx=8192`: las actas y el backlog caben con margen y el proceso midió 2,88 GiB.

## Experimento 3. La aguja en el pajar

- **Hipótesis:** con un contexto que no contiene todo el pajar se perderá la aguja del principio o del medio; un contexto suficiente permitirá encontrarla en cualquier posición.
- **Método:** `granite4:micro`, temperatura 0, `num_predict=20`; una ejecución por combinación de longitud/posición/contexto. En el pajar sintético se insertó la aguja antes de la frase `round(posición × número_de_frases)`. Después se repitió con las cuatro actas y `backlog.json`; se insertó por posición relativa al texto concatenado. Se sanitizó el detalle médico del acta del 24/11 antes de la llamada local.

### Pajar sintético

| Frases | Posición | `num_ctx` | Tokens procesados | Encontrada | Segundos | Respuesta |
| ---: | ---: | ---: | ---: | --- | ---: | --- |
| 50 | 0,0 | 2.048 | 992 | Sí | 6,6 | 7342 |
| 50 | 0,0 | 8.192 | 992 | Sí | 7,4 | 7342 |
| 50 | 0,5 | 2.048 | 992 | Sí | 7,1 | 7342 |
| 50 | 0,5 | 8.192 | 992 | Sí | 8,1 | 7342 |
| 50 | 1,0 | 2.048 | 992 | Sí | 6,8 | 7342 |
| 50 | 1,0 | 8.192 | 992 | Sí | 7,5 | 7342 |
| 400 | 0,0 | 2.048 | 1.026 | No | 6,4 | 1234 |
| 400 | 0,0 | 8.192 | 7.423 | Sí | 11,8 | 7342 |
| 400 | 0,5 | 2.048 | 1.026 | No | 6,5 | 1234 |
| 400 | 0,5 | 8.192 | 7.423 | Sí | 11,8 | 7342 |
| 400 | 1,0 | 2.048 | 1.026 | Sí | 6,4 | 7342 |
| 400 | 1,0 | 8.192 | 7.423 | Sí | 11,7 | 7342 |

### Documentos de Faro 2.0

El corpus sanitizado ocupa 2.638 tokens tiktoken. La columna «tokens procesados» incluye el formato de chat de Ollama.

| Corpus | Posición | `num_ctx` | Tokens procesados | Encontrada | Segundos | Respuesta |
| --- | ---: | ---: | ---: | --- | ---: | --- |
| Actas + backlog | 0,0 | 2.048 | 1.026 | No | 6,4 | 123 |
| Actas + backlog | 0,0 | 8.192 | 3.055 | Sí | 8,6 | 7342 |
| Actas + backlog | 0,5 | 2.048 | 1.026 | No | 6,9 | 123 |
| Actas + backlog | 0,5 | 8.192 | 3.056 | Sí | 8,6 | 7342 |
| Actas + backlog | 1,0 | 2.048 | 1.026 | Sí | 6,8 | 7342 |
| Actas + backlog | 1,0 | 8.192 | 3.054 | Sí | 8,6 | 7342 |

- **Conclusión:** 50 frases caben en 2K; 400 frases requieren 8K para recuperar la aguja en todas las posiciones. Con 2K se pierde el dato al principio y en medio; al final sí se recupera. Los documentos reales dan el mismo patrón: 1/3 aciertos a 2K y 3/3 a 8K.
- **Decisión:** reservar al menos 8K para actas y backlog actuales, revisar el contexto al crecer el corpus y recuperar solo fragmentos pertinentes mediante RAG en lugar de añadir todos los documentos.

## Experimento 4. Diversidad según temperatura

- **Hipótesis:** al aumentar la temperatura aumentará la variedad de nombres generados.
- **Método:** cinco llamadas por temperatura a `granite4:micro`, con el prompt «Propón un nombre corto para un asistente de IA de PMO Copilot que resume actas y backlog. Responde solo con el nombre». La diversidad es respuestas distintas normalizadas con `strip().lower()`, divididas por cinco.

| Temperatura | Respuestas | Distintas | Diversidad |
| ---: | --- | ---: | ---: |
| 0,0 | Cobot; Cobot; Cobot; Cobot; Cobot | 1/5 | 0,20 |
| 0,7 | Otter; Otter; PMO Pilot; Copilote; Pulse | 4/5 | 0,80 |
| 1,5 | NotepadBot; PulseNote; Pilot; Cobrain; Otter | 5/5 | 1,00 |

- **Conclusión y decisión:** la diversidad creció con la temperatura. Usar 0 para extracción y clasificación; probar 0,7 para propuestas creativas. No usar 1,5 para datos que deban ser consistentes.

## Experimento 5. Velocidad local frente al servidor

- **Hipótesis:** el servidor compartido podría generar más tokens por segundo que el portátil.
- **Método local:** endpoint OpenAI-compatible de Ollama en `http://localhost:11434/v1`, modelo `granite4:micro`. Prompt: resumen del estado de Faro 2.0. Cuatro llamadas de hasta 200 tokens; se descartó la primera como calentamiento y se midieron las tres restantes.

| Llamada | Tokens de salida | Segundos | Tokens/s |
| ---: | ---: | ---: | ---: |
| Calentamiento | 198 | 6,29 | 31,5 |
| 1 | 199 | 3,84 | 51,8 |
| 2 | 199 | 3,89 | 51,2 |
| 3 | 199 | 3,84 | 51,8 |
| **Media medida** | — | — | **51,6** |

### Adenda del 15/12/2026: servidor compartido

El 4/12 el servidor no estaba configurado y no se midió. El 15/12, con acceso al servidor del curso (Ollama en la red privada de Tailscale), se repitió el **mismo método** con [`anexos_p03/exp5_velocidad.py`](anexos_p03/exp5_velocidad.py): cuatro llamadas de hasta 200 tokens, temperatura 0, la primera descartada. El prompt es genérico, sin datos de las actas ni del backlog. Para separar el efecto del hardware del efecto del modelo, se midió **el mismo `granite4:micro`** en un segundo portátil del equipo y en el servidor, y dos modelos mayores en el servidor. Datos por llamada en [`anexos_p03/exp5_velocidad.json`](anexos_p03/exp5_velocidad.json).

| Dónde | Modelo | Calentamiento (tokens/s) | Llamada 1 | Llamada 2 | Llamada 3 | **Media** |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Portátil A (medición del 4/12, tabla anterior) | `granite4:micro` | 31,5 | 51,8 | 51,2 | 51,8 | **51,6** |
| Portátil B, solo CPU | `granite4:micro` | 4,7 | 5,4 | 5,7 | 5,2 | **5,4** |
| Servidor del curso | `granite4:micro` | 19,7 | 113,3 | 113,7 | 114,5 | **113,8** |
| Servidor del curso | `qwen3:8b` | 61,3 | 62,0 | 61,3 | 62,1 | **61,8** |
| Servidor del curso | `gemma4:12b` | 13,8 | 75,7 | 75,2 | 76,0 | **75,6** |

- **Hipótesis confirmada.** Con el mismo modelo, el servidor genera **2,2 veces más rápido** que el portátil más rápido del equipo y **21 veces más** que un portátil sin GPU. Como el modelo es el mismo, la diferencia es el hardware: la GPU del servidor frente a la CPU o la gráfica de cada portátil.
- **«Local» no es una cifra única.** Con el mismo modelo, los dos portátiles del equipo van de 5,4 a 51,6 tokens/s. Una respuesta de 200 tokens tarda unos 4 s en uno y más de 35 s en el otro.
- **En el servidor, un modelo de 8B (61,8 tokens/s) va más rápido que `granite4:micro` en cualquier portátil del equipo.** Los apuntes de la sesión 3 dicen que más parámetros significa «menos velocidad», y es cierto con el mismo hardware (en el servidor, `qwen3:8b` va a la mitad que `granite4:micro`). Pero cambiar de hardware pesa más que cambiar de modelo: usar uno mayor ya no obliga a esperar más, siempre que haya conexión.
- **El calentamiento del servidor es la carga del modelo en memoria** (9,6 s para `granite4:micro` y 14,5 s para `gemma4:12b` en la primera llamada). Si el servidor descarga el modelo entre usos, la primera pregunta de una sesión, o de una demo, es lenta.
- **Límites de la medición.** Es una sola tanda a las 12:06, con el servidor poco cargado. Es compartido por los tres equipos, así que con carga irá más lento: eso se mide en la prueba de carga de la sesión 13. `qwen3:8b` dedica parte de los 200 tokens a razonar antes de responder, así que la respuesta útil es más corta de lo que indica la cifra.
- **Conclusión:** el trabajo pesado (evaluaciones completas, comparaciones de modelos, modelos de 8B o más) se hace en el servidor. El desarrollo diario y las pruebas, que usan el LLM falso, se pueden hacer en local. Ver «Decisiones para el asistente».

## Decisiones para el asistente

- Modelo local por defecto: `granite4:micro`; `num_ctx=8192` para el corpus actual de actas y backlog. *Actualización del 15/12:* con conexión al servidor del curso, `qwen3:8b` es el modelo preferente (experimento 5: 61,8 tokens/s; en la evaluación de la práctica 7 es el único de los tres modelos probados que cumple los cuatro umbrales del checklist, con citas 0,889 frente a 0,500 de `granite4:micro`; ver [`resultados_rag_qwen3_8b.json`](../evals/resultados_rag_qwen3_8b.json)). `granite4:micro` en local queda como alternativa sin conexión. El modelo se elige en el `.env`, sin cambiar el código.
- Temperatura 0 para extraer acciones, clasificar riesgos y generar cifras; 0,7 para proponer nombres o redacción creativa.
- Mantener actas y backlog en local: contienen información personal y la política del equipo prohíbe enviar estos datos a servicios no aprobados. *Actualización del 15/12:* el servidor del curso no es un servicio externo. Está en una red privada (Tailscale) con acceso solo para el curso, y hace el papel de la pasarela interna Faro-IA que exige ATL-ARQ-005, así que lo tratamos como servicio aprobado. Aun así, los datos Restringidos (ATL-SEG-002) se sanean antes de indexar, como en la práctica 5, de modo que tampoco al servidor le llegan datos de salud.
- El corpus actual cabe en 8K, pero el asistente debe usar RAG al crecer los documentos y citar las fuentes de sus informes.
- ~~Medir el servidor compartido antes de decidir qué cargas mover allí.~~ Medido el 15/12 (experimento 5). En el servidor: evaluaciones completas, comparaciones de modelos y modelos de 8B o más. En local: desarrollo, pruebas con el LLM falso y trabajo sin conexión. Pendiente: medir el servidor con carga en la sesión 13.
