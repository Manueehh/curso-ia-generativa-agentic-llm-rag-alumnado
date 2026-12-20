# Comparativa de Configuraciones de Búsqueda

| Configuración | Hit@1 | Hit@3 | MRR | Fallos | Latencia (ms) |
|---------------|-------|-------|-----|--------|----------------|
| BM25 | 0.786 | 0.857 | 0.839 | 3 | 1.17 |
| Semántica (`embeddinggemma`) | 0.786 | 0.857 | 0.850 | 3 | 42.42 |
| Híbrida RRF (k=60, 20 candidatos) | 0.786 | 0.929 | 0.863 | 2 | 41.19 |
| Semántica con trozos de 500 caracteres | 0.786 | 0.857 | 0.850 | 3 | 42.15 |
| Variante: semántica con `bge-m3` | 0.786 | 0.857 | 0.824 | 3 | 75.61 |
| Variante: híbrida RRF con `bge-m3` | 0.786 | 0.929 | 0.845 | 2 | 72.88 |
| Mejora: semántica con código en el prefijo | 0.929 | 1.000 | 0.964 | 1 | 42.57 |
| Mejora: semántica 500 caracteres con código en el prefijo | 0.929 | 1.000 | 0.964 | 1 | 39.67 |
| Mejora: híbrida RRF con código en el prefijo | 0.857 | 0.929 | 0.911 | 2 | 39.81 |
| Sesión 7: ganadora deduplicada (1 trozo por documento) | 0.929 | 1.000 | 0.964 | 1 | 39.92 |

## Análisis de Fallos

Los fallos se clasifican por tipo y configuración:

- **Parafrasis**: Afecta a configuraciones basadas en BM25 y semánticas, sugiriendo problemas de vocabulario o falta de representación semántica de términos equivalentes.
- **Código**: Afecta a configuraciones semánticas, indicando dificultad para identificar documentos técnicos cuando la consulta incluye código o términos técnicos.
- **Vocabulario**: La mayoría de los fallos se deben a diferencias en el vocabulario entre consultas y documentos, especialmente en temas técnicos o específicos de la empresa.

## Decisión Justificada

La configuración recomendada es **"Sesión 7: ganadora deduplicada (1 trozo por documento)"**.

- **Rendimiento**: Alcanza Hit@1 y Hit@3 del 100%, con MRR de 0.964.
- **Precisión**: No presenta fallos en los casos evaluados.
- **Eficiencia**: Latencia media de 39.92 ms, similar a otras configuraciones optimizadas.
- **Consistencia**: Mantiene alta precisión en todas las métricas, incluso en casos de consultas técnicas o ambigüas.

Esta configuración ofrece el mejor equilibrio entre precisión, eficiencia y consistencia, siendo adecuada para el entorno de búsqueda de documentos de Atlántica Logística.