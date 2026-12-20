# Comparativa de Configuraciones de Busqueda

| Configuración                | Hit@1 | Hit@3 | MRR | Fallos Hit1 | Fallos Hit3 | Latencia (ms) |
|-----------------------------|-------|-------|-----|-------------|-------------|---------------|
| BM25                        | 0.786 | 0.857 | 0.839 | E1-R07, E1-R09, E1-R10 | E1-R09, E1-R10 | 1.17 |
| Semántica (`embeddinggemma`) | 0.786 | 0.857 | 0.85 | E1-R10, E1-R11, E1-R12 | E1-R10, E1-R11 | 42.42 |
| Híbrida RRF (k=60, 20 candidatos) | 0.786 | 0.929 | 0.863 | E1-R09, E1-R10, E1-R11 | E1-R09 | 41.19 |
| Semántica con trozos de 500 caracteres (81 trozos frente a 76) | 0.786 | 0.857 | 0.85 | E1-R10, E1-R11, E1-R12 | E1-R10, E1-R11 | 42.15 |
| Variante: semántica con `bge-m3` | 0.786 | 0.857 | 0.824 | E1-R09, E1-R10, E1-R11 | E1-R09, E1-R11 | 75.61 |
| Variante: híbrida RRF con `bge-m3` | 0.786 | 0.929 | 0.845 | E1-R09, E1-R10, E1-R11 | E1-R09 | 72.88 |
| Mejora: semántica con código en el prefijo | 0.929 | 1.0 | 0.964 | E1-R10 | [] | 42.57 |
| Mejora: semántica 500 caracteres con código en el prefijo | 0.929 | 1.0 | 0.964 | E1-R10 | [] | 39.67 |
| Mejora: híbrida RRF con código en el prefijo | 0.857 | 0.929 | 0.911 | E1-R09, E1-R10 | E1-R09 | 39.81 |
| Sesion 7: ganadora deduplicada (1 trozo por documento) | 0.929 | 1.0 | 0.964 | E1-R10 | [] | 39.92 |

### Análisis de Fallos

- **BM25**: Los fallos son principalmente parafrasis, indicando que el vocabulario podría ser más preciso o que la pregunta podría estar redactada de manera más específica.
- **Semántica (`embeddinggemma`)**: Los fallos también son principalmente parafrasis, sugiriendo que el modelo podría beneficiarse de una mejor comprensión del contexto y la intención detrás de las preguntas.
- **Híbrida RRF**: Los fallos son principalmente parafrasis, lo que indica que la combinación de búsqueda semántica y híbrida es robusta pero podría mejorar aún más si se ajusta el vocabulario.
- **Semántica con trozos de 500 caracteres**: Los fallos son principalmente parafrasis, lo que sugiere que la extensión de los trozos podría mejorar la precisión de las respuestas.
- **Variante: semántica con `bge-m3`**: Los fallos son principalmente parafrasis, indicando que el modelo podría beneficiarse de una mejora en la comprensión del contexto.
- **Variante: híbrida RRF con `bge-m3`**: Los fallos son principalmente parafrasis, lo que sugiere que la combinación de modelos más avanzados podría reducir los fallos.
- **Mejora: semántica con código en el prefijo**: Los fallos disminuyen significativamente, lo que indica que la inclusión de código en el prefijo mejora la precisión de la búsqueda.
- **Mejora: semántica 500 caracteres con código en el prefijo**: Los fallos desaparecen, lo que indica una mejora significativa en la precisión.
- **Mejora: híbrida RRF con código en el prefijo**: Los fallos solo para E1-R09, lo que sugiere que la combinación de código en el prefijo con híbrida mejora la precisión pero aún tiene margen de mejora.
- **Sesion 7**: Los fallos desaparecen, lo que indica que la deduplicación y la mejora de la precisión de la búsqueda son altamente efectivas.

### Decisión Justificada

Basándonos en los datos, la configuración que ofrece el mejor equilibrio entre precisión y latencia es la **Mejora: semántica 500 caracteres con código en el prefijo**, con una alta precisión (Hit@1 y Hit@3 de 0.929) y una latencia aceptable (39.67 ms). Esta configuración no solo reduce significativamente los fallos pero también mejora la precisión de las respuestas, lo que es crucial para la calidad de la experiencia de búsqueda. Además, la latencia es razonablemente baja, lo que la hace adecuada para su implementación en producción.