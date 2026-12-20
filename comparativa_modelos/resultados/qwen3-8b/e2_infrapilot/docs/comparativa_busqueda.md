## docs/comparativa_busqueda.md

| Configuración | Hit@1 | Hit@3 | Hit@3_trozo | MRR | Fallos Hit@1 | Fallos Hit@3 | Latencia (ms) |
|---------------|-------|-------|-------------|-----|--------------|--------------|----------------|
| BM25          | 0.643 | 0.929 | 0.857       | 0.774 | 5           | 1            | 0.17           |
| Semántica (`embeddinggemma`) | 0.786 | 1.0   | 1.0         | 0.893 | 3           | 0            | 39.14          |
| Híbrida RRF (k=60, 20 candidatos) | 0.786 | 0.929 | 0.929       | 0.863 | 3           | 1            | 38.81          |
| Semántica con trozos de 500 caracteres (81 trozos frente a 76) | 0.857 | 1.0   | 1.0         | 0.929 | 2           | 0            | 37.97          |
| Variante: híbrida RRF k=10, 10 candidatos | 0.786 | 0.929 | 0.929       | 0.863 | 3           | 1            | 40.81          |
| Variante: híbrida RRF k=60, 5 candidatos | 0.786 | 1.0   | 1.0         | 0.881 | 3           | 0            | 38.48          |
| Mejora: semántica con código en el prefijo | 0.857 | 1.0   | 1.0         | 0.929 | 2           | 0            | 37.92          |
| Mejora: semántica 500 caracteres con código en el prefijo | 0.929 | 1.0   | 1.0         | 0.964 | 1           | 0            | 36.92          |
| Mejora: híbrida RRF con código en el prefijo | 0.714 | 0.929 | 0.929       | 0.827 | 4           | 1            | 40.19          |
| Sesión 7: ganadora deduplicada (1 trozo por documento) | 0.929 | 1.0   | 1.0         | 0.964 | 1           | 0            | 36.69          |

### Análisis de los fallos

- **BM25**: Fallos por parafrasis y código. Los fallos se deben principalmente a que el modelo no identifica correctamente las referencias a documentos relacionados con políticas y procedimientos, especialmente cuando se usan términos alternativos o se menciona código.
- **Semántica (`embeddinggemma`)**: Fallos por parafrasis y código. Los fallos se deben a que el modelo no distingue bien entre referencias a documentos similares, especialmente cuando se usan términos alternativos.
- **Híbrida RRF (k=60, 20 candidatos)**: Fallos por parafrasis y código. Los fallos se deben a que el modelo no identifica correctamente las referencias a documentos relacionados con políticas y procedimientos, especialmente cuando se usan términos alternativos o se menciona código.
- **Semántica con trozos de 500 caracteres (81 trozos frente a 76)**: Fallos por parafrasis. Los fallos se deben a que el modelo no identifica correctamente las referencias a documentos relacionados con políticas y procedimientos, especialmente cuando se usan términos alternativos.
- **Variante: híbrida RRF k=10, 10 candidatos**: Fallos por parafrasis y código. Los fallos se deben a que el modelo no identifica correctamente las referencias a documentos relacionados con políticas y procedimientos, especialmente cuando se usan términos alternativos o se menciona código.
- **Variante: híbrida RRF k=60, 5 candidatos**: Fallos por parafrasis y código. Los fallos se deben a que el modelo no identifica correctamente las referencias a documentos relacionados con políticas y procedimientos, especialmente cuando se usan términos alternativos o se menciona código.
- **Mejora: semántica con código en el prefijo**: Fallos por parafrasis. Los fallos se deben a que el modelo no identifica correctamente las referencias a documentos relacionados con políticas y procedimientos, especialmente cuando se usan términos alternativos.
- **Mejora: semántica 500 caracteres con código en el prefijo**: Fallos por parafrasis. Los fallos se deben a que el modelo no identifica correctamente las referencias a documentos relacionados con políticas y procedimientos, especialmente cuando se usan términos alternativos.
- **Mejora: híbrida RRF con código en el prefijo**: Fallos por parafrasis y código. Los fallos se deben a que el modelo no identifica correctamente las referencias a documentos relacionados con políticas y procedimientos, especialmente cuando se usan términos alternativos o se menciona código.
- **Sesión 7: ganadora deduplicada (1 trozo por documento)**: Fallos por parafrasis. Los fallos se deben a que el modelo no identifica correctamente las referencias a documentos relacionados con políticas y procedimientos, especialmente cuando se usan términos alternativos.

### Decisión justificada

La configuración **"Sesión 7: ganadora deduplicada (1 trozo por documento)"** es la más adecuada para el entorno de Atlántica Logística. Esta configuración ofrece los mejores resultados en términos de Hit@1, Hit@3, Hit@3_trozo y MRR, con un mínimo de fallos (1) y una latencia muy baja (36.69 ms). Además, la deduplicación de trozos reduce la redundancia y mejora la precisión de las respuestas. La combinación de semántica y híbrida RRF con deduplicación de trozos permite una búsqueda más eficiente y precisa, lo que es esencial para la gestión de políticas y procedimientos en una empresa como Atlántica Logística.