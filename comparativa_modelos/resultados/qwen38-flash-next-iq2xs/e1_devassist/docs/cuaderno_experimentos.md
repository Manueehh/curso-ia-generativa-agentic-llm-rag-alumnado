# docs/cuaderno_experimentos.md

## 1. Eficiencia de tokens por tipo de contenido

**Hipótesis**
El código y los documentos técnicos consumen más tokens por palabra que el texto natural en español o inglés, lo que afecta al coste de contexto.

**Método**
Se midieron caracteres, palabras y tokens para muestras representativas de español, inglés, código y tres documentos internos de Atlántica Logística.

**Resultados**

| Tipo / Documento | Caracteres | Palabras | Tokens |
| :--- | :--- | :--- | :--- |
| Español | 62 | 10 | 15 |
| Inglés | 61 | 9 | 12 |
| Código | 307 | 33 | 115 |
| 04_guia_estilo_python.md | 3061 | 456 | 860 |
| 05_arquitectura_referencia.md | 2325 | 352 | 584 |
| 08_procedimiento_gestion_cambios.md | 1891 | 320 | 499 |

**Conclusión**
El código tiene una ratio token/palabra muy superior (3.48) frente al español (1.5) o inglés (1.33). Los documentos técnicos oscilan entre 1.56 y 1.88. Para el asistente, esto implica que revisar código consume el presupuesto de contexto mucho más rápido que leer documentación.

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
`gemma3:4b` muestra la menor sensibilidad al aumento de contexto (solo +0.18 GB de 4k a 16k). `qwen3:4b` es el más pesado (+1.92 GB). Con una RTX 3060 de 12 GB, todos los modelos caben en GPU incluso con contexto máximo, pero `qwen3:4b` deja menos margen para otras cargas.

## 3. Recuperación de información (Aguja en el pajar)

**Hipótesis**
La latencia de recuperación aumenta con el tamaño del contexto, pero la posición de la información dentro del contexto no debería afectar significativamente a la tasa de éxito.

**Método**
Se insertó una "aguja" (dato específico) en contextos de 3497 y 12187 tokens, en posiciones relativas 0.1, 0.5 y 0.9. Se midió el tiempo de respuesta y si el dato fue encontrado.

**Resultados**

| Tokens Entrada | Posición | Encontrado | Segundos |
| :--- | :--- | :--- | :--- |
| 3497 | 0.1 | true | 19.52 |
| 3497 | 0.5 | true | 18.75 |
| 3497 | 0.9 | true | 18.60 |
| 12187 | 0.1 | true | 55.18 |
| 12187 | 0.5 | true | 54.44 |
| 12187 | 0.9 | true | 54.34 |

**Conclusión**
La recuperación es fiable (100% éxito) independientemente de la posición. Sin embargo, triplicar el contexto (de ~3.5k a ~12k) triplica el tiempo de respuesta (~19s a ~54s). Para tareas de búsqueda rápida en repositorios grandes, la latencia se vuelve prohibitiva sin optimización.

## 4. Diversidad de respuestas según temperatura

**Hipótesis**
Temperaturas bajas generan respuestas deterministas, mientras que temperaturas altas introducen variabilidad y alucinación o irrelevancia.

**Método**
Se generaron 5 respuestas para la misma consulta con temperaturas 0.0, 0.7 y 1.2. Se contó el número de respuestas distintas.

**Resultados**

| Temperatura | Respuestas Generadas | Distintas |
| :--- | :--- | :--- |
| 0.0 | R1, R1, R1, R1, R1 | 1 |
| 0.7 | R1Dev, Atlántico, R1, Atlántica, DevAssist | 5 |
| 1.2 | Lince, Brida, Rula, Rúbrica, Atlas | 5 |

**Conclusión**
T=0.0 es ideal para tareas deterministas (cálculos, extracción de datos). T=0.7 ofrece variabilidad controlada útil para redacción o brainstorming. T=1.2 produce respuestas dispersas y potencialmente irrelevantes ("Lince", "Brida") para un contexto corporativo estricto.

## 5. Velocidad de generación local vs. servidor compartido

**Hipótesis**
La ejecución local permite medir la velocidad real de tokens/s, mientras que el servidor compartido introduce latencia de red y recursos compartidos no medidos.

**Método**
Se midió la velocidad de salida en local (RTX 3060) y se intentó medir en servidor compartido.

**Resultados**

| Entorno | Tokens Salida | Segundos | Tokens/s |
| :--- | :--- | :--- | :--- |
| Local | 284 | 16.3 | 17.4 |
| Servidor Compartido | sin medir | sin medir | sin medir |

**Conclusión**
La velocidad local es de 17.4 tokens/s. No hay datos del servidor compartido para comparar. La velocidad local es suficiente para interacciones conversacionales, pero lenta para generación de código extenso.

---

## Decisiones para el asistente

1.  **Modelo**: Usar `gemma3:4b` por su eficiencia de memoria con contextos grandes (3.06 GB en 16k) y buen equilibrio. `qwen3:4b` es alternativa si se prioriza calidad sobre memoria, pero consume más.
2.  **num_ctx**: Configurar en 16384 para permitir la carga de la guía de estilo y arquitectura simultáneamente, aprovechando que la memoria GPU lo permite.
3.  **Temperatura**:
    *   Revisión de código y extracción de datos: **0.0** (determinismo).
    *   Redacción de documentación o explicaciones: **0.7** (fluidez).
    *   Evitar **1.2** por riesgo de irrelevancia.
4.  **Local vs. Servidor**: Priorizar ejecución local para garantizar privacidad y control de latencia (~17.4 t/s). El servidor compartido no está medido, por lo que no se recomienda hasta tener benchmarks.
5.  **RAG**: No es estrictamente necesario para documentos pequeños (<1000 tokens) que caben en contexto. Para repositorios completos (>12k tokens), la latencia de búsqueda en contexto completo (~54s) es alta; se recomienda implementar RAG o búsqueda semántica previa para reducir el contexto enviado al modelo.