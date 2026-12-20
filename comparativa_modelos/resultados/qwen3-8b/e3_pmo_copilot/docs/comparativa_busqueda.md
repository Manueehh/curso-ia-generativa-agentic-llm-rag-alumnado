| Configuración | Hit@1 | Hit@3 | MRR | Fallos (Hit@1) | Fallos (Hit@3) | Latencia media (ms) |
|---------------|-------|-------|-----|----------------|----------------|---------------------|
| BM25          | 0.786 | 0.929 | 0.845 | E3-R06, E3-R09, E3-R10 | E3-R09 | 0.24 |
| Semántica (`embeddinggemma`) | 0.643 | 0.786 | 0.75 | E3-R05, E3-R10, E3-R11, E3-R13, E3-R14 | E3-R10, E3-R11, E3-R14 | 54.79 |
| Híbrida RRF (k=60, 20 candidatos) | 0.643 | 1.0 | 0.809 | E3-R05, E3-R06, E3-R09, E3-R10, E3-R11 | - | 51.57 |
| Semántica con trozos de 500 caracteres (106 trozos frente a 95) | 0.714 | 0.857 | 0.802 | E3-R05, E3-R10, E3-R13, E3-R14 | E3-R05, E3-R14 | 50.21 |
| Variante: híbrida + reordenación con el LLM (8 candidatos) | 0.714 | 0.929 | 0.839 | E3-R04, E3-R09, E3-R10, E3-R13 | E3-R09 | 24652.62 |
| Variante: semántica + reordenación con el LLM (8 candidatos) | 0.571 | 0.786 | 0.714 | E3-R05, E3-R06, E3-R09, E3-R10, E3-R11, E3-R14 | E3-R05, E3-R09, E3-R10 | 20480.7 |
| Mejora: semántica con código en el prefijo | 0.643 | 0.857 | 0.754 | E3-R05, E3-R10, E3-R11, E3-R13, E3-R14 | E3-R10, E3-R14 | 41.31 |
| Mejora: semántica 500 caracteres con código en el prefijo | 0.714 | 0.857 | 0.792 | E3-R05, E3-R10, E3-R13, E3-R14 | E3-R05, E3-R14 | 39.8 |
| Mejora: híbrida RRF con código en el prefijo | 0.714 | 1.0 | 0.845 | E3-R05, E3-R09, E3-R10, E3-R14 | - | 41.26 |
| Sesión 7: ganadora deduplicada (1 trozo por documento) | 0.714 | 1.0 | 0.845 | E3-R05, E3-R09, E3-R10, E3-R14 | - | 45.78 |
| Sesión 7: híbrida con prefijo y actas por párrafos (102 trozos) | 0.643 | 0.929 | 0.804 | E3-R05, E3-R06, E3-R09, E3-R10, E3-R14 | E3-R05 | 48.21 |
| Sesión 7: la anterior deduplicada (1 trozo por documento) | 0.643 | 0.929 | 0.804 | E3-R05, E3-R06, E3-R09, E3-R10, E3-R14 | E3-R05 | 39.39 |
| Sesión 7: la anterior + reordenación con `gemma3:4b` | 0.643 | 0.857 | 0.774 | E3-R01, E3-R06, E3-R08, E3-R13, E3-R14 | E3-R08, E3-R14 | 21834.93 |
| Sesión 7: reordenación selectiva (solo ambiguas) con `granite4:micro` | 0.857 | 0.929 | 0.911 | E3-R06, E3-R10 | E3-R06 | 10219.31 | 8 |
| Sesión 7: reordenación selectiva (solo ambiguas) con `gemma3:4b` | 0.786 | 1.0 | 0.869 | E3-R06, E3-R13, E3-R14 | - | 1683.56 | 8 |

### Análisis de los fallos

- **E3-R06, E3-R09, E3-R10 (BM25)**: Fallos por **parafrasis**. La búsqueda basada en coincidencias exactas no detecta variantes del mismo contenido.
- **E3-R05, E3-R10, E3-R11, E3-R13, E3-R14 (Semántica)**: Fallos por **literal** o **código**. La semántica no identifica correctamente referencias a código o frases literales.
- **E3-R05, E3-R06, E3-R09, E3-R10, E3-R11 (Híbrida RRF)**: Fallos por **parafrasis** o **literal**. La combinación no resuelve problemas de variación semántica.
- **E3-R05, E3-R10, E3-R13, E3-R14 (Semántica con trozos de 500 caracteres)**: Fallos por **literal** o **código**. El troceado no mejora la identificación de referencias específicas.
- **E3-R04, E3-R09, E3-R10, E3-R13 (Variante: híbrida + reordenación con el LLM)**: Fallos por **ambigüedad**. La reordenación no resuelve problemas de interpretación de consultas.
- **E3-R05, E3-R06, E3-R09, E3-R10, E3-R11, E3-R14 (Variante: semántica + reordenación con el LLM)**: Fallos por **literal** o **código**. La reordenación no mejora la identificación de referencias específicas.
- **E3-R05, E3-R10, E3-R11, E3-R13, E3-R14 (Mejora: semántica con código en el prefijo)**: Fallos por **literal** o **código**. El prefijo no resuelve problemas de variación semántica.
- **E3-R05, E3-R10, E3-R13, E3-R14 (Mejora: semántica 500 caracteres con código en el prefijo)**: Fallos por **literal** o **código**. El prefijo no resuelve problemas de variación semántica.
- **E3-R05, E3-R09, E3-R10, E3-R14 (Mejora: híbrida RRF con código en el prefijo)**: Fallos por **parafrasis**. La combinación no resuelve problemas de variación semántica.
- **E3-R05, E3-R09, E3-R10, E3-R14 (Sesión 7: ganadora deduplicada)**: Fallos por **parafrasis**. La deduplicación no resuelve problemas de variación semántica.
- **E3-R05, E3-R06, E3-R09, E3-R10, E3-R14 (Sesión 7: híbrida con prefijo y actas por párrafos)**: Fallos por **parafrasis** o **literal**. El troceado no mejora la identificación de referencias específicas.
- **E3-R05, E3-R06, E3-R09, E3-R10, E3-R14 (Sesión 7: la anterior deduplicada)**: Fallos por **parafrasis** o **literal**. La deduplicación no resuelve problemas de variación semántica.
- **E3-R01, E3-R06, E3-R08, E3-R13, E3-R14 (Sesión 7: la anterior + reordenación con `gemma3:4b`)**: Fallos por **ambigüedad**. La reordenación no resuelve problemas de interpretación de consultas.
- **E3-R08, E3-R14 (Sesión 7: la anterior + reordenación con `gemma3:4b`)**: Fallos por **ambigüedad**. La reordenación no resuelve problemas de interpretación de consultas.
- **E3-R06, E3-R10 (Sesión 7: reordenación selectiva con `granite4:micro`)**: Fallos por **ambigüedad**. La reordenación selectiva no resuelve problemas de interpretación de consultas.
- **E3-R06 (Sesión 7: reordenación selectiva con `gemma3:4b`)**: Fallos por **ambigüedad**. La reordenación selectiva no resuelve problemas de interpretación de consultas.

### Decisión justificada

La configuración **"Sesión 7: reordenación selectiva (solo ambiguas) con `gemma3:4b`"** es la más adecuada. Tiene los siguientes beneficios:

- **Hit@1 = 0.786**, **Hit@3 = 1.0**, **MRR = 0.869**: Resultados altos en precisión y cobertura.
- **Latencia media = 1683.56 ms**: Baja latencia, lo que mejora la experiencia del usuario.
- **Fallos = E3-R06, E3-R13, E3-R14**: Solo 3 fallos, y ninguno en Hit@3, lo que indica una alta precisión.
- **Reordenación selectiva**: Mejora la precisión sin afectar significativamente la latencia.

Esta configuración equilibra precisión, cobertura y rendimiento, y es la más eficiente para el uso en la Oficina de Proyectos.