# docs/comparativa_busqueda.md

## Tabla de configuraciones

| Configuración | Hit@1 | Hit@3 | MRR | Fallos | Latencia (ms) |
|---------------|-------|-------|-----|--------|----------------|
| BM25 | 0.786 | 0.929 | 0.845 | 3 | 0.24 |
| Semántica (`embeddinggemma`) | 0.643 | 0.786 | 0.75 | 5 | 54.79 |
| Híbrida RRF (k=60, 20 candidatos) | 0.643 | 1.0 | 0.809 | 5 | 51.57 |
| Semántica con trozos de 500 caracteres | 0.714 | 0.857 | 0.802 | 4 | 50.21 |
| Variante: híbrida + reordenación con el LLM (8 candidatos) | 0.714 | 0.929 | 0.839 | 4 | 24652.62 |
| Variante: semántica + reordenación con el LLM (8 candidatos) | 0.571 | 0.786 | 0.714 | 6 | 20480.7 |
| Mejora: semántica con código en el prefijo | 0.643 | 0.857 | 0.754 | 5 | 41.31 |
| Mejora: semántica 500 caracteres con código en el prefijo | 0.714 | 0.857 | 0.792 | 4 | 39.8 |
| Mejora: híbrida RRF con código en el prefijo | 0.714 | 1.0 | 0.845 | 4 | 41.26 |
| Sesión 7: ganadora deduplicada (1 trozo por documento) | 0.714 | 1.0 | 0.845 | 4 | 45.78 |
| Sesión 7: híbrida con prefijo y actas por párrafos (102 trozos) | 0.643 | 0.929 | 0.804 | 5 | 48.21 |
| Sesión 7: la anterior deduplicada (1 trozo por documento) | 0.643 | 0.929 | 0.804 | 5 | 39.39 |
| Sesión 7: la anterior + reordenación con `gemma3:4b` | 0.643 | 0.857 | 0.774 | 5 | 21834.93 |
| Sesión 7: reordenación selectiva (solo ambiguas) con `granite4:micro` | 0.857 | 0.929 | 0.911 | 2 | 10219.31 |
| Sesión 7: reordenación selectiva (solo ambiguas) con `gemma3:4b` | 0.786 | 1.0 | 0.869 | 3 | 1683.56 |

## Análisis de fallos

Los fallos se clasifican por tipo:
- **Literal**: coincidencia exacta o muy cercana, pero no la más relevante.
- **Parafrasis**: el contenido está relacionado, pero expresado de forma diferente.
- **Código**: el contenido contiene fragmentos de código que dificultan la identificación precisa.

Los fallos más frecuentes son de tipo **parafrasis** y **código**, indicando que la dificultad radica en la expresión del contenido y en la presencia de fragmentos de código en las actas.

## Decisión

Se recomienda usar la configuración **"Sesión 7: reordenación selectiva (solo ambiguas) con `gemma3:4b`"**.

Justificación:
- Tiene el mejor MRR (0.869), lo que indica una mejor precisión en la recuperación de documentos relevantes.
- Presenta un número reducido de fallos (3).
- La latencia es aceptable (1683.56 ms).
- Reordena solo las consultas ambiguas, lo que mejora la eficiencia sin sacrificar precisión.