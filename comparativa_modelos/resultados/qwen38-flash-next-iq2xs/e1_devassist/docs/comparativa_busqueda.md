# Comparativa de Estrategias de Recuperación (RAG)

## 1. Tabla de Configuraciones Medidas

| Configuración | Hit@1 | Hit@3 | MRR | Latencia (ms) | Fallos Hit@1 | Fallos Hit@3 |
| :--- | :---: | :---: | :---: | :---: | :--- | :--- |
| BM25 | 0.786 | 0.857 | 0.839 | 1.17 | E1-R07, E1-R09, E1-R10 | E1-R09, E1-R10 |
| Semántica (`embeddinggemma`) | 0.786 | 0.857 | 0.850 | 42.42 | E1-R10, E1-R11, E1-R12 | E1-R10, E1-R11 |
| Híbrida RRF (k=60, 20 cand.) | 0.786 | 0.929 | 0.863 | 41.19 | E1-R09, E1-R10, E1-R11 | E1-R09 |
| Semántica 500 chars | 0.786 | 0.857 | 0.850 | 42.15 | E1-R10, E1-R11, E1-R12 | E1-R10, E1-R11 |
| Semántica `bge-m3` | 0.786 | 0.857 | 0.824 | 75.61 | E1-R09, E1-R10, E1-R11 | E1-R09, E1-R11 |
| Híbrida RRF `bge-m3` | 0.786 | 0.929 | 0.845 | 72.88 | E1-R09, E1-R10, E1-R11 | E1-R09 |
| **Semántica + código en prefijo** | **0.929** | **1.000** | **0.964** | **42.57** | E1-R10 | Ninguno |
| **Semántica 500c + código prefijo** | **0.929** | **1.000** | **0.964** | **39.67** | E1-R10 | Ninguno |
| Híbrida RRF + código prefijo | 0.857 | 0.929 | 0.911 | 39.81 | E1-R09, E1-R10 | E1-R09 |
| **Sesión 7: Ganadora dedup.** | **0.929** | **1.000** | **0.964** | **39.92** | E1-R10 | Ninguno |

## 2. Análisis de los Fallos

Los fallos se concentran en tres tipos de consulta y fuentes documentales específicas:

### A. Vocabulario y Parafraseo (Fallo en BM25 y Híbrida base)
*   **Consultas afectadas:** E1-R07, E1-R09, E1-R10.
*   **Fuentes:** `04_guia_estilo_python.md`, `05_arquitectura_referencia.md`, `02_politica_seguridad_informacion.md`.
*   **Diagnóstico:** BM25 falla sistemáticamente en estas consultas (E1-R07, E1-R09, E1-R10) porque el usuario no utiliza las palabras exactas del documento (parafraseo). La búsqueda semántica base (`embeddinggemma`) resuelve E1-R07 pero falla en E1-R09 y E1-R10, indicando que la distancia semántica no es suficiente para conectar la pregunta reformulada con el texto original sin contexto adicional.

### B. Código y Sintaxis (Fallo en Semántica base)
*   **Consultas afectadas:** E1-R11, E1-R12.
*   **Fuentes:** `04_guia_estilo_python.md`, `05_arquitectura_referencia.md`.
*   **Diagnóstico:** Las búsquedas semánticas puras (`embeddinggemma` y `bge-m3`) fallan en recuperar el documento correcto para consultas de código (E1-R11, E1-R12). Los embeddings tienden a agrupar conceptos abstractos, pero pierden precisión en fragmentos de código o referencias técnicas específicas si no hay una señal clara. La variante `bge-m3` empeora ligeramente el MRR en estos casos.

### C. Ambigüedad y Contexto (Fallo persistente en E1-R10)
*   **Consulta afectada:** E1-R10 (fuente `02_politica_seguridad_informacion.md`).
*   **Diagnóstico:** Esta consulta falla en **todas** las configuraciones, incluso en las ganadoras (Hit@1 = 0.929, pero E1-R10 sigue siendo un fallo en Hit@1). Esto sugiere una ambigüedad intrínseca en la pregunta o una superposición de contenido entre `02_politica_seguridad_informacion.md` y otros documentos (como `04_guia_estilo_python.md` o `09_metodologia_proyectos.md`), donde la respuesta correcta está dispersa o la pregunta es demasiado genérica para una recuperación top-1 precisa sin re-ranking avanzado.

### D. Impacto del Troceado (Chunking)
*   Cambiar el tamaño de trozo a 500 caracteres (`Semántica con trozos de 500 caracteres`) **no mejora** los resultados respecto a la configuración base (mismos fallos E1-R10, E1-R11, E1-R12). Esto indica que el problema no es la longitud del contexto, sino la representación semántica del contenido (especialmente código y parafraseo).

## 3. Decisión Justificada

**Configuración recomendada:** **Sesión 7: ganadora deduplicada (1 trozo por documento)** o su equivalente técnico **"Semántica 500 caracteres con código en el prefijo"**.

### Justificación basada en datos:

1.  **Precisión Máxima (Hit@3 = 1.000):** Esta configuración recupera el documento correcto en el top-3 para **todas** las consultas evaluadas, eliminando los fallos de recuperación total presentes en BM25 y semántica base.
2.  **Mejora Significativa en Hit@1 (0.929 vs 0.786):** La inclusión del **código en el prefijo** (o la deduplicación efectiva) mejora el Hit@1 en un 14.3 puntos porcentuales. Esto resuelve los fallos de código (E1-R11, E1-R12) y la mayoría de los fallos de parafraseo (E1-R07, E1-R09).
3.  **Latencia Aceptable (39.67 - 39.92 ms):** Aunque es ~35x más lenta que BM25 (1.17 ms), es comparable a la semántica base (42.42 ms) y significativamente más rápida que `bge-m3` (75.61 ms). Para un asistente de desarrollo, una latencia de ~40 ms es imperceptible frente a la mejora en la calidad de la respuesta.
4.  **Robustez frente a `bge-m3`:** La variante con `bge-m3` tiene mayor latencia (72-75 ms) y peor MRR (0.824-0.845) sin mejorar el Hit@1 sobre `embeddinggemma`. No hay justificación para usarla.
5.  **Superioridad sobre Híbrida RRF:** La Híbrida RRF base tiene un Hit@3 de 0.929 (falla E1-R09) y un Hit@1 de 0.786. La configuración ganadora supera esto con Hit@3 de 1.000 y Hit@1 de 0.929.

### Conclusión Operativa
Se debe implementar la estrategia de **Semántica con `embeddinggemma` + Prefijo de Código + Deduplicación por Documento**. Esto maximiza la precisión (Hit@3=100%) y mantiene una latencia baja (<40ms). El único fallo residual (E1-R10) requiere revisión de la pregunta de evaluación o del documento fuente, no de la estrategia de búsqueda.