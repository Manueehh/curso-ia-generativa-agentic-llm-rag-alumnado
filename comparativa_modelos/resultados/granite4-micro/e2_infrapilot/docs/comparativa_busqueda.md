# Comparativa de Configuraciones de Busqueda

| Configuración | Hit@1 | Hit@3 | MRR | Fallos | Latencia (ms) |
|--------------|-------|-------|-----|--------|--------------|
| BM25 | 0.643 | 0.929 | 0.774 | E2-R06, E2-R07, E2-R10, E2-R11, E2-R12 | 0.17 |
| Semántica (`embeddinggemma`) | 0.786 | 1.0 | 0.893 | E2-R10, E2-R11, E2-R13 | 39.14 |
| Híbrida RRF (k=60, 20 candidatos) | 0.786 | 0.929 | 0.863 | E2-R06, E2-R10, E2-R12 | 38.81 |
| Semántica con trozos de 500 caracteres (81 trozos frente a 76) | 0.857 | 1.0 | 0.929 | E2-R10, E2-R13 | 37.97 |
| Variante: híbrida RRF k=10, 10 candidatos | 0.786 | 0.929 | 0.863 | E2-R06, E2-R10, E2-R12 | 40.81 |
| Variante: híbrida RRF k=60, 5 candidatos | 0.786 | 1.0 | 0.881 | E2-R06, E2-R10, E2-R12 | 38.48 |
| Mejora: semántica con código en el prefijo | 0.857 | 1.0 | 0.929 | E2-R10, E2-R11 | 37.92 |
| Mejora: semántica 500 caracteres con código en el prefijo | 0.929 | 1.0 | 0.964 | E2-R10 | 36.92 |
| Mejora: híbrida RRF con código en el prefijo | 0.714 | 0.929 | 0.827 | E2-R06, E2-R07, E2-R10, E2-R12 | 40.19 |
| Sesion 7: ganadora deduplicada (1 trozo por documento) | 0.929 | 1.0 | 0.964 | E2-R10 | 36.69 |

### Análisis de Fallos

- **BM25**: Los fallos están principalmente relacionados con la falta de claridad en la pregunta y la necesidad de más contexto (E2-R06, E2-R07, E2-R10, E2-R11, E2-R12).
- **Semántica (`embeddinggemma`)**: Los fallos también indican problemas de claridad en la pregunta y la necesidad de contexto adicional (E2-R10, E2-R11, E2-R13).
- **Híbrida RRF (k=60, 20 candidatos)**: Los fallos sugieren que la búsqueda no captura completamente la intención del usuario debido a la complejidad de la pregunta o la falta de contexto (E2-R06, E2-R10, E2-R12).
- **Semántica con trozos de 500 caracteres**: Los fallos indican que la búsqueda no captura completamente la intención del usuario debido a la complejidad de la pregunta o la falta de contexto (E2-R10, E2-R13).
- **Mejora: semántica con código en el prefijo**: Los fallos sugieren que la búsqueda no captura completamente la intención del usuario debido a la complejidad de la pregunta o la falta de contexto (E2-R10, E2-R11).
- **Mejora: semántica 500 caracteres con código en el prefijo**: Solo un fallo, E2-R10, indicando que la búsqueda no captura completamente la intención del usuario debido a la complejidad de la pregunta o la falta de contexto.
- **Mejora: híbrida RRF con código en el prefijo**: Los fallos sugieren que la búsqueda no captura completamente la intención del usuario debido a la complejidad de la pregunta o la falta de contexto (E2-R06, E2-R07, E2-R10, E2-R12).
- **Sesión 7**: Solo un fallo, E2-R10, indicando que la búsqueda no captura completamente la intención del usuario debido a la complejidad de la pregunta o la falta de contexto.

### Decisión Justificada

Basándonos en los resultados, la configuración que ha obtenido los mejores resultados en términos de Hit@1, Hit@3 y MRR, al tiempo que tiene la menor latencia, es la **Mejora: semántica 500 caracteres con código en el prefijo**. Esta configuración ha logrado capturar con éxito la intención del usuario en la mayoría de los casos (solo un fallo) y ha proporcionado una latencia aceptablemente baja (36.92 ms). Además, ha superado a otras configuraciones en términos de precisión y relevancia de los resultados. Por lo tanto, se recomienda utilizar esta configuración para mejorar la experiencia de búsqueda y la satisfacción del usuario.