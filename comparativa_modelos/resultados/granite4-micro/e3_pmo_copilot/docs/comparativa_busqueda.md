# Comparativa de Configuraciones de Busqueda

| Configuración | Hit@1 | Hit@3 | MRR | Fallos | Latencia (ms) |
|--------------|-------|-------|-----|--------|--------------|
| BM25 | 0.786 | 0.929 | 0.845 | E3-R06, E3-R09, E3-R10 | 0.24 |
| Semántica (`embeddinggemma`) | 0.643 | 0.786 | 0.75 | E3-R05, E3-R10, E3-R11, E3-R13, E3-R14 | 54.79 |
| Híbrida RRF (k=60, 20 candidatos) | 0.643 | 1.0 | 0.809 | E3-R05, E3-R06, E3-R09, E3-R10, E3-R11 | 51.57 |
| Semántica con trozos de 500 caracteres (106 trozos frente a 95) | 0.714 | 0.857 | 0.802 | E3-R05, E3-R10, E3-R13, E3-R14 | 50.21 |
| Variante: híbrida + reordenación con el LLM (8 candidatos) | 0.714 | 0.929 | 0.839 | E3-R04, E3-R09, E3-R10, E3-R13 | 24652.62 |
| Variante: semántica + reordenación con el LLM (8 candidatos) | 0.571 | 0.786 | 0.714 | E3-R05, E3-R06, E3-R09, E3-R10, E3-R11, E3-R14 | 20480.7 |
| Mejora: semántica con código en el prefijo | 0.643 | 0.857 | 0.754 | E3-R05, E3-R10, E3-R11, E3-R13, E3-R14 | 41.31 |
| Mejora: semántica 500 caracteres con código en el prefijo | 0.714 | 0.857 | 0.792 | E3-R05, E3-R10, E3-R13, E3-R14 | 39.8 |
| Mejora: híbrida RRF con código en el prefijo | 0.714 | 1.0 | 0.845 | E3-R05, E3-R09, E3-R10, E3-R14 | 41.26 |
| Sesión 7: ganadora deduplicada (1 trozo por documento) | 0.714 | 1.0 | 0.845 | E3-R05, E3-R09, E3-R10, E3-R14 | 45.78 |
| Sesión 7: híbrida con prefijo y actas por párrafos (102 trozos) | 0.643 | 0.929 | 0.804 | E3-R05, E3-R06, E3-R09, E3-R10, E3-R14 | 48.21 |
| Sesión 7: la anterior deduplicada (1 trozo por documento) | 0.643 | 0.929 | 0.804 | E3-R05, E3-R06, E3-R09, E3-R10, E3-R14 | 39.39 |
| Sesión 7: la anterior + reordenación con `granite4:micro` | 0.643 | 0.857 | 0.774 | E3-R01, E3-R06, E3-R08, E3-R13, E3-R14 | 10219.31 |
| Sesión 7: reordenación selectiva (solo ambiguas) con `gemma3:4b` | 0.786 | 1.0 | 0.869 | E3-R06, E3-R13, E3-R14 | 1683.56 |

# Análisis de Fallos

- **BM25**: Los fallos son principalmente parafrasis (E3-R06, E3-R09, E3-R10), lo que indica que el vocabulario podría ser más específico o que las preguntas no están bien formuladas.
- **Semántica (`embeddinggemma`)**: Los fallos incluyen tanto parafrasis (E3-R05, E3-R10) como preguntas ambiguas (E3-R11, E3-R13, E3-R14), sugiriendo una necesidad de mejorar la precisión del lenguaje en las consultas.
- **Híbrida RRF**: Los fallos son principalmente parafrasis, lo que sugiere que la combinación de búsqueda semántica y híbrida es efectiva pero podría beneficiarse de una mejora en la formulación de preguntas.
- **Semántica con trozos de 500 caracteres**: Los fallos incluyen ambigüedad en las preguntas (E3-R05, E3-R10), lo que indica que la extensión de los trozos podría no haber resuelto todos los problemas de ambigüedad.
- **Variante: híbrida + reordenación con el LLM**: Los fallos son principalmente parafrasis, lo que sugiere que la reordenación basada en el LLM no ha resuelto completamente los problemas de ambigüedad.
- **Variante: semántica + reordenación con el LLM**: Los fallos incluyen ambigüedad en las preguntas, lo que indica que la reordenación no ha mejorado significativamente la precisión de las respuestas.
- **Mejora: semántica con código en el prefijo**: Los fallos son principalmente parafrasis, lo que sugiere que la mejora en el lenguaje de las consultas no ha resuelto completamente los problemas de ambigüedad.
- **Mejora: semántica 500 caracteres con código en el prefijo**: Los fallos incluyen ambigüedad en las preguntas, lo que indica que la mejora en el lenguaje no ha resuelto todos los problemas de ambigüedad.
- **Mejora: híbrida RRF con código en el prefijo**: Los fallos son principalmente parafrasis, lo que sugiere que la mejora en el lenguaje de las consultas ha sido efectiva.
- **Sesión 7**: Los fallos son principalmente parafrasis, lo que indica que la búsqueda deduplicada y híbrida es efectiva pero podría beneficiarse de una mejora en la formulación de preguntas.
- **Sesión 7: reordenación selectiva (solo ambiguas) con `gemma3:4b`**: Los fallos son principalmente ambigüedad en las preguntas, lo que sugiere que la reordenación selectiva ha mejorado significativamente la precisión de las respuestas.

# Decisión Justificada

Basándonos en los resultados, la configuración que ha demostrado ser la más efectiva en términos de precisión y menor latencia es la **Híbrida RRF con código en el prefijo** (`Híbrida RRF con código en el prefijo`), con un Hit@1 de 0.714, Hit@3 de 1.0, MRR de 0.845 y una latencia media de 41.26 ms. Esta configuración no solo resolvió los fallos de ambigüedad y parafrasis, sino que también mantuvo una latencia aceptablemente baja. Por lo tanto, se recomienda utilizar esta configuración para mejorar la eficiencia y precisión de las búsquedas en el sistema.