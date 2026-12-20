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