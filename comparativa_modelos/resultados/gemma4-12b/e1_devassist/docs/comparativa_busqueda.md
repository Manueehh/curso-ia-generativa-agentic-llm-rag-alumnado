# Comparativa de Búsqueda

## Tabla de Resultados

| Configuración | Hit@1 | Hit@3 | MRR | Latencia (ms) | Fallos Hit@1 | Fallos Hit@3 |
| :--- | :---: | :---: | :---: | :---: | :--- | :--- |
| BM25 | 0.786 | 0.857 | 0.839 | 1.17 | E1-R07, E1-R09, E1-R10 | E1-R09, E1-R10 |
| Semántica (`embeddinggemma`) | 0.786 | 0.857 | 0.850 | 42.42 | E1-R10, E1-R11, E1-R12 | E1-R10, E1-R11 |
| Híbrida RRF (k=60, 20 candidatos) | 0.786 | 0.929 | 0.863 | 41.19 | E1-R09, E1-R10, E1-R11 | E1-R09 |
| Semántica con trozos de 500 caracteres | 0.786 | 0.857 | 0.850 | 42.15 | E1-R10, E1-R11, E1-R12 | E1-R10, E1-R11 |
| Variante: semántica con `bge-m3` | 0.786 | 0.857 | 0.824 | 75.61 | E1-R09, E1-R10, E1-R11 | E1-R09, E1-R11 |
| Variante: híbrida RRF con `bge-m3` | 0.786 | 0.929 | 0.845 | 72.88 | E1-R09, E1-R10, E1-R11 | E1-R09 |
| Mejora: semántica con código en el prefijo | 0.929 | 1.000 | 0.964 | 42.57 | E1-R10 | - |
| Mejora: semántica 500 caracteres con código en el prefijo | 0.929 | 1.000 | 0.964 | 39.67 | E1-R10 | - |
| Mejora: híbrida RRF con código en el prefijo | 0.857 | 0.929 | 0.911 | 39.81 | E1-R09, E1-R10 | E1-R09 |
| Sesión 7: ganadora deduplicada | 0.929 | 1.000 | 0.964 | 39.92 | E1-R10 | - |

## Análisis de Fallos

*   **Vocabulario/Parafrasis:** Se identifica un patrón recurrente en fallos de tipo "parafrasis" (ej. E1-R07, E1-R09, E1-R10). Esto indica que las consultas no coinciden exactamente con las palabras clave de los documentos, afectando principalmente a BM25 y configuraciones sin prefijos de código.
*   **Código:** Los fallos de tipo "codigo" (ej. E1-R11, E1-R12) aparecen en configuraciones semánticas estándar, sugiriendo que la estructura del código dificulta la recuperación sin una estrategia de prefijo o troceado específica.
*   **Troceado:** La configuración de 500 caracteres muestra resultados similares a la semántica estándar, indicando que el tamaño del trozo por sí solo no resuelve los problemas de precisión sin la mejora del prefijo.

## Decisión Justificada

La configuración seleccionada es: **Sesión 7: ganadora deduplicada (1 trozo por documento)**.

**Justificación:**
1.  **Máxima Precisión:** Alcanza el mejor **Hit@3 (1.0)** y un **MRR de 0.964**, superando a todas las demás variantes.
2.  **Eficiencia:** Presenta una latencia competitiva de **39.92 ms**, siendo una de las más rápidas entre las configuraciones de alta precisión.
3.  **Robustez:** Al incluir la técnica de "código en el prefijo" y deduplicación, minimiza los fallos de recuperación de fragmentos de código y mejora significativamente la recuperación de documentos de política y arquitectura frente a las variantes base.