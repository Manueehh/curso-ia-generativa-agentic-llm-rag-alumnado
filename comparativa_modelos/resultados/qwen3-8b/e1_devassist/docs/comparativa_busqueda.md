| Configuración | Hit@1 | Hit@3 | Hit@3_trozo | MRR | Fallos Hit@1 | Fallos Hit@3 | Latencia (ms) |
|---------------|-------|-------|-------------|-----|--------------|--------------|---------------|
| BM25          | 0.786 | 0.857 | 0.857       | 0.839 | ["E1-R07", "E1-R09", "E1-R10"] | ["E1-R09", "E1-R10"] | 1.17 |
| Semántica (`embeddinggemma`) | 0.786 | 0.857 | 0.857 | 0.85 | ["E1-R10", "E1-R11", "E1-R12"] | ["E1-R10", "E1-R11"] | 42.42 |
| Híbrida RRF (k=60, 20 candidatos) | 0.786 | 0.929 | 0.929 | 0.863 | ["E1-R09", "E1-R10", "E1-R11"] | ["E1-R09"] | 41.19 |
| Semántica con trozos de 500 caracteres (81 trozos frente a 76) | 0.786 | 0.857 | 0.857 | 0.85 | ["E1-R10", "E1-R11", "E1-R12"] | ["E1-R10", "E1-R11"] | 42.15 |
| Variante: semántica con `bge-m3` | 0.786 | 0.857 | 0.857 | 0.824 | ["E1-R09", "E1-R10", "E1-R11"] | ["E1-R09", "E1-R11"] | 75.61 |
| Variante: híbrida RRF con `bge-m3` | 0.786 | 0.929 | 0.929 | 0.845 | ["E1-R09", "E1-R10", "E1-R11"] | ["E1-R09"] | 72.88 |
| Mejora: semántica con código en el prefijo | 0.929 | 1.0 | 1.0 | 0.964 | ["E1-R10"] | [] | 42.57 |
| Mejora: semántica 500 caracteres con código en el prefijo | 0.929 | 1.0 | 1.0 | 0.964 | ["E1-R10"] | [] | 39.67 |
| Mejora: híbrida RRF con código en el prefijo | 0.857 | 0.929 | 0.929 | 0.911 | ["E1-R09", "E1-R10"] | ["E1-R09"] | 39.81 |
| Sesión 7: ganadora deduplicada (1 trozo por documento) | 0.929 | 1.0 | 1.0 | 0.964 | ["E1-R10"] | [] | 39.92 |

### Análisis de los fallos
- **E1-R07**: Fallo de **parafrasis**. La fuente es "04_guia_estilo_python.md". El top3 incluye documentos que no son relevantes, lo que sugiere un problema de **vocabulario** o **troceado**.
- **E1-R09**: Fallo de **parafrasis**. La fuente es "05_arquitectura_referencia.md". El top3 incluye documentos que no son relevantes, lo que sugiere un problema de **vocabulario** o **troceado**.
- **E1-R10**: Fallo de **parafrasis**. La fuente es "02_politica_seguridad_informacion.md". El top3 incluye documentos que no son relevantes, lo que sugiere un problema de **vocabulario** o **troceado**.
- **E1-R11**: Fallo de **código**. La fuente es "04_guia_estilo_python.md". El top3 incluye documentos que no son relevantes, lo que sugiere un problema de **vocabulario** o **troceado**.
- **E1-R12**: Fallo de **código**. La fuente es "05_arquitectura_referencia.md". El top3 incluye documentos que no son relevantes, lo que sugiere un problema de **vocabulario** o **troceado**.

### Decisión
La configuración **"Sesión 7: ganadora deduplicada (1 trozo por documento)"** es la más adecuada. Tiene los mejores valores de **Hit@1**, **Hit@3**, **Hit@3_trozo** y **MRR**, y no tiene fallos en **Hit@3**. Además, tiene una **latencia baja** (39.92 ms), lo que la hace eficiente. La mejora en el **troceado** y la **deduplicación** de los trozos parece haber resuelto los problemas de **vocabulario** y **troceado** que afectaban a las demás configuraciones.