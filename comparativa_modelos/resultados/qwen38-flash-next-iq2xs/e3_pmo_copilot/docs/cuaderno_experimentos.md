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