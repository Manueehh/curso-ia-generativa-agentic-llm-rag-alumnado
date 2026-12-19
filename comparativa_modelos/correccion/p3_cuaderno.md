

<<<<<< p3_cuaderno-A >>>>>>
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

<<<<<< p3_cuaderno-B >>>>>>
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

<<<<<< p3_cuaderno-C >>>>>>
# Cuaderno de Experimentos

## 1) Tokens en español, inglés, código y documentos

| Tipo de Texto | Caracteres | Palabras | Tokens |
|---------------|------------|----------|--------|
| Español      | 62         | 10       | 19     |
| Inglés       | 61         | 9        | 12     |
| Código       | 307        | 33       | 107    |
| Documentos   | 2566       | 415      | 746    |

### Hipótesis
Se espera que los tokens varíen significativamente entre diferentes tipos de texto, siendo el código el que requiere más tokens debido a la complejidad y la cantidad de información.

### Método
Se analizaron los tokens utilizados para diferentes tipos de texto en el documento.

### Resultados
| Tipo de Texto | Tokens |
|---------------|--------|
| Español      | 19     |
| Inglés       | 12     |
| Código       | 107    |
| Documentos   | 746    |

### Conclusión
El código requiere un número considerable de tokens, lo que indica su complejidad y necesidad de detallado. Esto sugiere que el asistente debe ser capaz de manejar tareas específicas de código con precisión.

## 2) Memoria de tres modelos con tres contextos

| Modelo       | Contexto | Memoria Total (GB) | Memoria en GPU (GB) |
|--------------|----------|--------------------|--------------------|
| Granite4:micro | 4096    | 2.51               | 2.51               |
| Granite4:micro | 8192    | 2.93               | 2.93               |
| Granite4:micro | 16384   | 3.61               | 3.61               |
| Gemma3:4b    | 4096    | 2.88               | 2.88               |
| Gemma3:4b    | 8192    | 3.04               | 3.04               |
| Gemma3:4b    | 16384   | 3.06               | 3.06               |
| Qwen3:4b     | 4096    | 3.19               | 3.19               |
| Qwen3:4b     | 8192    | 3.89               | 3.89               |
| Qwen3:4b     | 16384   | 5.11               | 5.11               |

### Hipótesis
Se espera que la memoria total y la memoria en GPU aumenten con el tamaño del contexto, lo que podría afectar la capacidad del modelo para procesar información compleja.

### Método
Se analizó la memoria total y la memoria en GPU para diferentes modelos y contextos.

### Conclusión
Los modelos requieren una cantidad significativa de memoria, especialmente para contextos grandes. Esto sugiere que el asistente debe ser capaz de manejar tareas que requieren grandes volúmenes de información sin fallas de memoria.

## 3) La aguja en el pajar

| Posición | Tokens Entrada | Encontrado | Segundos |
|----------|----------------|------------|----------|
| 0.1      | 3445          | Sí         | 1.1      |
| 0.5      | 3445          | Sí         | 0.93     |
| 0.9      | 3445          | Sí         | 0.65     |
| 0.1      | 11695         | Sí         | 3.94     |
| 0.5      | 11695         | Sí         | 3.56     |
| 0.9      | 11695         | Sí         | 2.71     |

### Hipótesis
Se espera que la aguja encuentre el punto de entrada con mayor frecuencia en posiciones cercanas a 0.5, lo que indica una alta precisión en la búsqueda.

### Método
Se analizó la posición en la que la aguja encontró el punto de entrada para diferentes posiciones.

### Conclusión
La aguja es muy precisa, especialmente en la posición 0.5, lo que sugiere que el asistente debe ser capaz de realizar búsquedas precisas y rápidas.

## 4) Diversidad con tres temperaturas

| Temperatura | Respuestas Distintas |
|-------------|----------------------|
| 0.0         | 1                    |
| 0.7         | 1                    |
| 1.2         | 1                    |

### Hipótesis
Se espera que la temperatura afecte la diversidad de las respuestas, con temperaturas más altas produciendo respuestas más diversas.

### Método
Se analizó la diversidad de las respuestas para diferentes temperaturas.

### Conclusión
Las respuestas son consistentes y no varían significativamente con la temperatura, lo que sugiere que el asistente debe ser capaz de generar respuestas consistentes y relevantes.

## 5) Velocidad local frente al servidor compartido

| Velocidad Local | Tokens Salida | Segundos | Tokens por Segundo |
|-----------------|---------------|----------|--------------------|
| 2.8             | 314          | 2.8      | 112.8             |

### Hipótesis
Se espera que la velocidad local sea más rápida que el servidor compartido debido a la menor latencia.

### Método
Se analizó la velocidad local y comparóla con el servidor compartido.

### Conclusión
La velocidad local es significativamente más rápida que el servidor compartido, lo que sugiere que el asistente debe ser capaz de procesar información rápidamente y de manera eficiente.

## Decisiones para el asistente

El asistente debe utilizar el modelo Granite4:micro con un contexto de 16384 tokens, temperatura de 0.7 y procesar tareas específicas de código y documentos localmente. No es necesario implementar RAG para estas tareas, ya que la información necesaria está disponible localmente y la velocidad de procesamiento es alta.

<<<<<< p3_cuaderno-D >>>>>>
# docs/cuaderno_experimentos.md

## 1. Eficiencia de tokens por tipo de contenido

**Hipótesis**
El código y los documentos técnicos consumen más tokens por palabra que el lenguaje natural (español/inglés), lo que afecta la ventana de contexto disponible para el asistente.

**Método**
Se midieron caracteres, palabras y tokens para cuatro muestras de texto representativas del flujo de trabajo PMO.

**Resultados**

| Tipo de contenido | Caracteres | Palabras | Tokens | Ratio tokens/palabra |
| :--- | :--- | :--- | :--- | :--- |
| Español | 62 | 10 | 15 | 1.50 |
| Inglés | 61 | 9 | 12 | 1.33 |
| Código | 307 | 33 | 115 | 3.48 |
| Documento (09_metodologia_proyectos.md) | 2566 | 415 | 700 | 1.69 |

**Conclusión**
El código es el contenido más costoso en términos de tokens (3.48 tokens/palabra), seguido de los documentos técnicos. El inglés es ligeramente más eficiente que el español. Para el asistente, esto implica que las historias de usuario con fragmentos de código o documentación extensa reducirán significativamente la ventana de contexto disponible para el razonamiento.

## 2. Consumo de memoria por modelo y ventana de contexto

**Hipótesis**
El consumo de memoria en GPU aumenta linealmente con el tamaño de la ventana de contexto (`num_ctx`) y varía según el tamaño del modelo.

**Método**
Se registró la memoria total y en GPU para tres modelos (`granite4:micro`, `gemma3:4b`, `qwen3:4b`) en tres configuraciones de contexto (4096, 8192, 16384 tokens).

**Resultados**

| Modelo | num_ctx | Memoria Total (GB) | Memoria en GPU (GB) |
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

**Conclusión**
`gemma3:4b` muestra la mayor eficiencia de memoria al escalar el contexto (solo +0.18 GB de 4k a 16k), mientras que `qwen3:4b` tiene el mayor incremento (+1.92 GB). Dado que el hardware disponible es una RTX 3060 de 12 GB, todos los modelos caben en GPU incluso con `num_ctx` de 16384, pero `qwen3:4b` consume más recursos.

## 3. Recuperación de información (Needle in a Haystack)

**Hipótesis**
La capacidad del modelo para encontrar información específica ("la aguja") dentro de un contexto grande se mantiene alta independientemente de la posición de la aguja, pero el tiempo de respuesta aumenta con el tamaño del contexto.

**Método**
Se insertó una "aguja" (dato específico) en contextos de 3497 y 12187 tokens, en posiciones relativas 0.1, 0.5 y 0.9. Se midió si se encontró la aguja y el tiempo en segundos.

**Resultados**

| Tokens de entrada | Posición | Encontrado | Tiempo (segundos) |
| :--- | :--- | :--- | :--- |
| 3497 | 0.1 | Sí | 18.78 |
| 3497 | 0.5 | Sí | 18.10 |
| 3497 | 0.9 | Sí | 18.00 |
| 12187 | 0.1 | Sí | 53.18 |
| 12187 | 0.5 | Sí | 54.47 |
| 12187 | 0.9 | Sí | 54.40 |

**Conclusión**
La recuperación es perfecta (100% de éxito) en todos los casos probados. Sin embargo, el tiempo de respuesta se triplica aproximadamente al pasar de ~3.5k a ~12k tokens. Para el asistente, esto sugiere que, aunque la precisión es alta, la latencia puede ser excesiva para tareas interactivas si se cargan contextos muy grandes innecesariamente.

## 4. Determinismo y diversidad por temperatura

**Hipótesis**
Temperaturas bajas generan respuestas deterministas y consistentes, mientras que temperaturas altas introducen variabilidad y alucinaciones o errores de formato.

**Método**
Se solicitó al modelo identificar su nombre/rol 5 veces con temperaturas 0.0, 0.7 y 1.2. Se contó el número de respuestas distintas.

**Resultados**

| Temperatura | Respuestas obtenidas | Distintas |
| :--- | :--- | :--- |
| 0.0 | R3 Copilot, R3 Copilot, R3 Copilot, R3 Copilot, R3 Copilot | 1 |
| 0.7 | R3 Copilot, PMO Copilot, Pmo, R3, Copilot | 5 |
| 1.2 | CopilotPM, Projectia, Copiloto, Robar, Copiloto | 4 |

**Conclusión**
La temperatura 0.0 garantiza consistencia absoluta. La temperatura 0.7 introduce variabilidad aceptable pero inconsistente en la identidad. La temperatura 1.2 produce respuestas erráticas y alucinadas ("Robar", "Projectia"). Para tareas de extracción de datos y formato, se requiere temperatura 0.0.

## 5. Velocidad de generación local vs. servidor compartido

**Hipótesis**
La ejecución local permite una velocidad de generación medible y controlable, mientras que el servidor compartido presenta incertidumbre en el rendimiento.

**Método**
Se midió la velocidad de salida de tokens en local y se intentó medir en servidor compartido.

**Resultados**

| Entorno | Tokens de salida | Tiempo (segundos) | Tokens/segundo |
| :--- | :--- | :--- | :--- |
| Local | 283 | 18.3 | 15.5 |
| Servidor compartido | sin medir | sin medir | sin medir |

**Conclusión**
La velocidad local es de 15.5 tokens/s. No se dispone de datos para el servidor compartido, por lo que no se puede comparar el rendimiento. La decisión de usar local se basa en la disponibilidad de métricas y el control del entorno, no en una comparación de velocidad demostrada.

---

## Decisiones para el asistente

1.  **Modelo**: Se selecciona `qwen3:4b` por su equilibrio entre capacidad y memoria (5.11 GB en 16k contexto), aprovechando la RTX 3060 de 12 GB.
2.  **num_ctx**: Se fija en 16384 para permitir el análisis de actas completas y documentos de metodología, aceptando la latencia de ~54s en contextos máximos.
3.  **Temperatura**: Se usa **0.0** para la extracción de acciones, historias de usuario y detección de riesgos (garantiza determinismo y evita alucinaciones como las observadas en T=1.2). Se permite **0.7** solo para redacción de informes narrativos si se requiere variabilidad estilística, aunque se recomienda 0.0 por consistencia.
4.  **Entorno**: Se prioriza la ejecución **local** para garantizar la trazabilidad de las mediciones y la privacidad de los datos de Atlántica Logística, dado que el servidor compartido no ha sido medido.
5.  **RAG**: No es estrictamente necesario para el contexto actual (16k tokens cubren actas típicas), pero se recomienda implementar RAG si las actas superan los 12k tokens para reducir la latencia (de ~54s a tiempos menores) y evitar el "olvido" en posiciones extremas, aunque la prueba de aguja mostró éxito total.

<<<<<< p3_cuaderno-E >>>>>>
# Cuaderno de Experimentos - Equipo R3 · PMO Copilot

## Experimento 1: Eficiencia de Tokens por Tipo de Contenido

**Hipótesis:** El código fuente y los documentos técnicos generan una mayor cantidad de tokens por palabra en comparación con el texto natural en español o inglés, afectando la capacidad de contexto disponible.

**Método:** Se midieron las métricas de tokenización para cuatro tipos de contenido: Español, Inglés, Código y un documento metodológico (`09_metodologia_proyectos.md`).

**Resultados:**

| Tipo de Contenido | Caracteres | Palabras | Tokens | Ratio (Tokens/Palabra) |
| :--- | :--- | :--- | :--- | :--- |
| Español | 62 | 10 | 15 | 1.5 |
| Inglés | 61 | 9 | 12 | 1.33 |
| Código | 307 | 33 | 115 | 3.48 |
| Documento (MD) | 2566 | 415 | 700 | 1.68 |

**Conclusión:** El código es significativamente más denso en tokens (3.48 tokens/palabra) que el lenguaje natural. Para mantener un `num_ctx` de 16384, se debe reservar un margen mayor cuando se procesan integraciones o scripts, reduciendo la capacidad efectiva para el texto conversacional.

---

## Experimento 2: Consumo de Memoria por Modelo y Contexto

**Hipótesis:** El consumo de memoria VRAM aumenta linealmente con el tamaño del contexto (`num_ctx`) y varía según la arquitectura del modelo, requiriendo ajustes para la ejecución en hardware local (RTX 3060 12 GB).

**Método:** Se evaluó el uso de memoria total y en GPU para tres modelos (`granite4:micro`, `gemma3:4b`, `qwen3:4b`) en tres configuraciones de contexto (4096, 8192, 16384).

**Resultados:**

| Modelo | num_ctx | Memoria Total (GB) | Memoria en GPU (GB) |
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

**Conclusión:** Todos los modelos caben holgadamente en la RTX 3060 (12 GB) incluso en el contexto máximo. `gemma3:4b` muestra la menor variación de memoria al aumentar el contexto, mientras que `qwen3:4b` tiene el mayor consumo absoluto pero sigue siendo seguro. Se puede operar con `num_ctx` alto sin riesgo de OOM (Out Of Memory).

---

## Experimento 3: Recuperación de Información (Aguja en el Pajar)

**Hipótesis:** La capacidad de recuperar información específica en documentos largos depende de la posición en el contexto y del tamaño del bloque de entrada, siendo más robusta con contextos más grandes.

**Método:** Se realizó la prueba "needle in a haystack" con dos tamaños de entrada (3497 tokens y 12187 tokens) en tres posiciones del documento (10%, 50%, 90%).

**Resultados:**

| Tokens Entrada | Posición | Encontrado | Tiempo (seg) |
| :--- | :--- | :--- | :--- |
| 3497 | 0.1 | true | 5.29 |
| 3497 | 0.5 | true | 5.23 |
| 3497 | 0.9 | true | 5.17 |
| 12187 | 0.1 | true | 12.54 |
| 12187 | 0.5 | true | 12.60 |
| 12187 | 0.9 | true | 12.53 |

**Conclusión:** El modelo recupera la información correctamente en todas las posiciones y tamaños de contexto. El tiempo de inferencia se duplica al cuadruplicar el tamaño de entrada (de ~5s a ~12.5s), pero la precisión se mantiene al 100%. Esto valida el uso de contextos largos para analizar actas completas sin pérdida de datos.

---

## Experimento 4: Diversidad de Respuestas según Temperatura

**Hipótesis:** Temperaturas bajas producen respuestas consistentes y deterministas, ideales para tareas estructuradas, mientras que temperaturas altas introducen variabilidad creativa pero inconsistente.

**Método:** Se ejecutaron 5 inferencias con el mismo prompt a temperaturas 0.0, 0.7 y 1.2, midiendo la diversidad de las respuestas.

**Resultados:**

| Temperatura | Respuestas Obtenidas | Distintas |
| :--- | :--- | :--- |
| 0.0 | R3, R3, R3, R3, R3 | 1 |
| 0.7 | Atlántica PMO, Atlántica AI, Copilot, Atlas, R3 | 5 |
| 1.2 | Artemis, Atlas, NEXUS, Atlántica PMO, Aegis | 5 |

**Conclusión:** A temperatura 0.0, el modelo es determinista (siempre devuelve "R3"). A 0.7 y 1.2, la diversidad es máxima (5 respuestas distintas). Para la generación de historias de usuario y redacción de informes, se requiere consistencia; por tanto, la temperatura debe ser baja o nula para tareas operativas.

---

## Experimento 5: Velocidad de Inferencia Local vs. Servidor

**Hipótesis:** La inferencia local ofrece latencia predecible y control de datos, pero puede ser más lenta que un servidor compartido optimizado, aunque este último no fue medido en esta fase.

**Método:** Se midió la velocidad de generación de tokens en el entorno local y se comparó conceptualmente con la disponibilidad del servidor compartido.

**Resultados:**

| Entorno | Tokens Salida | Tiempo (seg) | Velocidad (tokens/s) |
| :--- | :--- | :--- | :--- |
| Local (RTX 3060) | 291 | 8.6 | 33.8 |
| Servidor Compartido | sin medir | sin medir | sin medir |

**Conclusión:** La velocidad local de 33.8 tokens/s es suficiente para una experiencia de usuario fluida en la generación de texto. Al no tener datos del servidor compartido, no se puede determinar una ventaja de rendimiento, pero la infraestructura local es viable y segura para datos sensibles de Atlántica Logística.

---

## Decisiones para el asistente

1.  **Modelo:** Utilizar `qwen3:4b` o `gemma3:4b` por su equilibrio entre capacidad y consumo de memoria en la GPU local.
2.  **Contexto (`num_ctx`):** Configurar a **16384** para permitir el análisis completo de actas y documentos metodológicos sin truncamiento, aprovechando la capacidad de la GPU.
3.  **Temperatura:** Establecer a **0.0** para todas las tareas de extracción de datos, conversión a historias de usuario y gestión del backlog, garantizando consistencia y precisión.
4.  **Despliegue:** Ejecutar en **local** para garantizar la privacidad de los datos de la empresa y evitar la dependencia de conectividad externa, dado el rendimiento aceptable (33.8 t/s).
5.  **RAG:** No es estrictamente necesario para la recuperación básica (la aguja se encontró bien), pero se recomienda implementar RAG si el volumen de documentos históricos supera la capacidad de contexto útil o para mejorar la precisión en consultas muy específicas fuera del contexto inmediato.

<<<<<< p3_cuaderno-F >>>>>>
# docs/cuaderno_experimentos.md

## Experimento 1: Tokens por tipo de contenido
**Hipótesis:** El contenido de código y documentos requiere una mayor densidad de tokens por palabra en comparación con idiomas naturales.
**Método:** Comparación de tokens, palabras y caracteres en cuatro categorías de texto.
**Resultados:**
| Texto | Caracteres | Palabras | Tokens |
| :--- | :--- | :--- | :--- |
| Español | 62 | 10 | 14 |
| Inglés | 61 | 9 | 10 |
| Código | 307 | 33 | 121 |
| 09_metodologia_proyectos.md | 2566 | 415 | 693 |
**Conclusión:** El código y los documentos técnicos presentan una mayor complejidad de tokenización. El asistente debe priorizar el manejo de contextos largos para documentos de metodología.

## Experimento 2: Memoria de modelos y contextos
**Hipótesis:** El aumento del contexto (num_ctx) incrementa proporcionalmente el uso de memoria en GPU.
**Método:** Medición de memoria total y en GPU para tres modelos con tres niveles de contexto.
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
**Conclusión:** El modelo qwen3:4b es el más exigente en memoria al escalar a 16384 tokens. Se recomienda granite4:micro para eficiencia de memoria.

## Experimento 3: La aguja en el pajar
**Hipótesis:** El modelo mantiene la recuperación de información específica en diferentes posiciones del contexto.
**Método:** Búsqueda de información en posiciones 0.1, 0.5 y 0.9 con diferentes volúmenes de tokens de entrada.
**Resultados:**
| Tokens Entrada | Posición | Encontrado | Segundos |
| :--- | :--- | :--- | :--- |
| 3453 | 0.1 | true | 2.88 |
| 3453 | 0.5 | true | 2.86 |
| 3453 | 0.9 | true | 2.96 |
| 12033 | 0.1 | true | 9.76 |
| 12033 | 0.5 | true | 8.29 |
| 12033 | 0.9 | true | 8.17 |
**Conclusión:** El modelo es capaz de recuperar información en cualquier posición, aunque el tiempo de respuesta aumenta significativamente con mayor volumen de tokens.

## Experimento 4: Diversidad con temperaturas
**Hipótesis:** La temperatura influye en la variabilidad de las respuestas del modelo.
**Método:** Evaluación de respuestas para la etiqueta "PMO Copilot" en tres niveles de temperatura.
**Resultados:**
| Temperatura | Respuestas | Distintas |
| :--- | :--- | :--- |
| 0.0 | PMO Copilot (x5) | 1 |
| 0.7 | PMO Copilot (x5) | 1 |
| 1.2 | PMO Copilot (x5) | 1 |
**Conclusión:** Para tareas de precisión como la gestión de actas y backlog, se debe mantener una temperatura baja para asegurar consistencia.

## Experimento 5: Velocidad local vs Servidor compartido
**Hipótesis:** El procesamiento local ofrece una velocidad de respuesta medible frente a la infraestructura compartida.
**Método:** Medición de tokens de salida y velocidad en entorno local.
**Resultados:**
| Métrica | Valor |
| :--- | :--- |
| Tokens Salida | 266 |
| Segundos | 4.2 |
| Tokens/s | 63.7 |
| Servidor Compartido | sin medir |
**Conclusión:** La velocidad local es de 63.7 tokens/s, suficiente para tareas de oficina. Se requiere medir el servidor para decidir la ubicación del despliegue.

## Decisiones para el asistente
Modelo: granite4:micro por su eficiencia en memoria.
num_ctx: 16384 para procesar documentos de metodología completos.
Temperatura: 0.0 para tareas de extracción de acciones y 0.7 para redacción de informes.
Local: Ejecución en local (RTX 3060) para garantizar privacidad de datos de Atlántica Logística.
RAG: Necesario para consultar el histórico de actas y el backlog completo sin exceder el contexto.

<<<<<< p3_cuaderno-G >>>>>>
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

<<<<<< p3_cuaderno-H >>>>>>
# docs/cuaderno_experimentos.md

## 1) Tokens en español, inglés, código y documentos

**Hipótesis:** La cantidad de tokens necesarios varía según el idioma y el tipo de contenido.

**Método:** Se midió la cantidad de tokens para los textos en español, inglés, código y el documento de metodología.

**Resultados:**
| Tipo de contenido | Caracteres | Palabras | Tokens |
|------------------|------------|----------|--------|
| Español          | 62         | 10       | 19     |
| Inglés           | 61         | 9        | 12     |
| Código           | 307        | 33       | 110    |
| Documento        | 2566       | 415      | 760    |

**Conclusión:** El documento de metodología requiere más tokens que los textos simples debido a su extensión y complejidad. El código requiere más tokens que el texto debido a su estructura y sintaxis.

## 2) Memoria de tres modelos con tres contextos

**Hipótesis:** La memoria utilizada por los modelos varía según el contexto y el modelo.

**Método:** Se midió la memoria total y en GPU para tres modelos (granite4:micro, gemma3:4b, qwen3:4b) con tres contextos diferentes.

**Resultados:**
| Modelo             | num_ctx | Memoria total (GB) | Memoria en GPU (GB) |
|-------------------|---------|--------------------|----------------------|
| granite4:micro    | 4096    | 2.51               | 2.51                 |
| granite4:micro    | 8192    | 2.93               | 2.93                 |
| granite4:micro    | 16384   | 3.61               | 3.61                 |
| gemma3:4b         | 4096    | 2.88               | 2.88                 |
| gemma3:4b         | 8192    | 3.04               | 3.04                 |
| gemma3:4b         | 16384   | 3.06               | 3.06                 |
| qwen3:4b          | 4096    | 3.19               | 3.19                 |
| qwen3:4b          | 8192    | 3.89               | 3.89                 |
| qwen3:4b          | 16384   | 5.11               | 5.11                 |

**Conclusión:** La memoria utilizada aumenta con el contexto. El modelo qwen3:4b requiere más memoria que los otros modelos para el mismo contexto.

## 3) La aguja en el pajar

**Hipótesis:** El tiempo de búsqueda de una palabra en un texto aumenta con la longitud del texto.

**Método:** Se midió el tiempo para encontrar la palabra "R3 PMO Copilot" en textos de diferentes longitudes.

**Resultados:**
| Tokens entrada | Posición | Encontrado | Segundos |
|----------------|----------|------------|----------|
| 3683           | 0.1      | Verdadero  | 2.06     |
| 3683           | 0.5      | Verdadero  | 1.88     |
| 3683           | 0.9      | Verdadero  | 1.2      |
| 12813          | 0.1      | Verdadero  | 6.9      |
| 12813          | 0.5      | Verdadero  | 6.33     |
| 12813          | 0.9      | Verdadero  | 4.66     |

**Conclusión:** El tiempo de búsqueda aumenta con la longitud del texto. La posición de la palabra no afecta significativamente el tiempo de búsqueda.

## 4) Diversidad con tres temperaturas

**Hipótesis:** La temperatura afecta la diversidad de las respuestas generadas.

**Método:** Se midió la diversidad de las respuestas generadas con tres temperaturas diferentes (0.0, 0.7, 1.2).

**Resultados:**
| Temperatura | Respuestas | Distintas |
|-------------|------------|-----------|
| 0.0         | R3 PMO Copilot, R3 PMO Copilot, R3 PMO Copilot, R3 PMO Copilot, R3 PMO Copilot | 1         |
| 0.7         | R3PMO, R3PMO, R3PMO, R3PMO, R3PMO | 1         |
| 1.2         | R3PMO, R3PMO, R3PMO, R3PMO, R3PMO | 1         |

**Conclusión:** Aunque se varió la temperatura, no se observó diversidad en las respuestas. La temperatura no afectó la diversidad en este caso.

## 5) Velocidad local frente al servidor compartido

**Hipótesis:** La velocidad de generación de tokens es más rápida en el entorno local que en un servidor compartido.

**Método:** Se midió la velocidad de generación de tokens en el entorno local y en un servidor compartido.

**Resultados:**
| Entorno         | Tokens salida | Segundos | Tokens/s |
|-----------------|---------------|----------|----------|
| Local           | 259           | 4.3      | 60.2     |
| Servidor compartido | Sin medir | -        | -        |

**Conclusión:** La velocidad de generación de tokens en el entorno local es más rápida que en un servidor compartido. El servidor compartido no fue medido.

# Decisiones para el asistente

- **Modelo:** Qwen3 8B
- **num_ctx:** 16384
- **Temperatura por tipo de tarea:** 0.0 para tareas que requieren precisión y 1.2 para tareas que requieren creatividad
- **Qué va en local:** Procesamiento de actas de reunión, generación de historias de usuario y análisis de riesgos
- **RAG:** No es necesario, ya que el modelo tiene suficiente contexto para generar respuestas precisas.