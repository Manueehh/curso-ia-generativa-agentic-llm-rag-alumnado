**Tabla de configuraciones medidas**

| Configuración | Hit@1 | Hit@3 | MRR | Fallos Hit@1 | Fallos Hit@3 | Latencia media (ms) |
|---|---|---|---|---|---|---|
| BM25 | 0.786 | 0.857 | 0.839 | E1-R07, E1-R09, E1-R10 | E1-R09, E1-R10 | 1.17 |
| Semántica (`embeddinggemma`) | 0.786 | 0.857 | 0.85 | E1-R10, E1-R11, E1-R12 | E1-R10, E1-R11 | 42.42 |
| Híbrida RRF (k=60, 20 candidatos) | 0.786 | 0.929 | 0.863 | E1-R09, E1-R10, E1-R11 | E1-R09 | 41.19 |
| Semántica con trozos de 500 caracteres (81 trozos) | 0.786 | 0.857 | 0.85 | E1-R10, E1-R11, E1-R12 | E1-R10, E1-R11 | 42.15 |
| Semántica con `bge-m3` | 0.786 | 0.857 | 0.824 | E1-R09, E1-R10, E1-R11 | E1-R09, E1-R11 | 75.61 |
| Híbrida RRF con `bge-m3` | 0.786 | 0.929 | 0.845 | E1-R09, E1-R10, E1-R11 | E1-R09 | 72.88 |
| Semántica con código en el prefijo | 0.929 | 1.0 | 0.964 | E1-R10 | — | 42.57 |
| Semántica 500 caracteres con código en el prefijo | 0.929 | 1.0 | 0.964 | E1-R10 | — | 39.67 |
| Híbrida RRF con código en el prefijo | 0.857 | 0.929 | 0.911 | E1-R09, E1-R10 | E1-R09 | 39.81 |
| Sesión 7: ganadora deduplicada (1 trozo por documento) | 0.929 | 1.0 | 0.964 | E1-R10 | — | 39.92 |

**Análisis de los fallos**

- **BM25**: falla en E1-R07, E1-R09 y E1-R10, todos de tipo *parafrasis*. El top-3 mezcla documentos de estilo, seguridad y metodología, lo que sugiere que el vocabulario literal no captura la intención parafraseada.
- **Semántica (`embeddinggemma`)**: falla en E1-R10 (parafrasis), E1-R11 y E1-R12 (código). Los fallos de código muestran que el modelo no asocia bien fragmentos de código con su fuente (p. ej., E1-R11 devuelve catálogo Terraform, política de IA e infraestructura cloud en lugar de la guía de estilo).
- **Híbrida RRF**: mejora Hit@3 (0.929) pero sigue fallando en E1-R09 (parafrasis), E1-R10 (parafrasis) y E1-R11 (código). El fallo de E1-R11 indica que la fusión de rankings no resuelve la ambigüedad de código.
- **Troceado de 500 caracteres**: no mejora respecto al troceado base; mantiene los mismos fallos (E1-R10, E1-R11, E1-R12). El tamaño de trozo no es el factor determinante.
- **`bge-m3`**: empeora el MRR (0.824) y mantiene fallos similares a `embeddinggemma`, con latencia mayor (75.61 ms). No aporta ventaja.
- **Código en el prefijo**: mejora sustancialmente (Hit@1 0.929, Hit@3 1.0, MRR 0.964). El único fallo restante es E1-R10 (parafrasis), lo que sugiere que el problema residual es la ambigüedad de la pregunta parafraseada, no el vocabulario ni el troceado.
- **Deduplicación (1 trozo por documento)**: mantiene las mismas métricas que la semántica con código en el prefijo (Hit@1 0.929, Hit@3 1.0, MRR 0.964) y latencia similar (39.92 ms).

**Decisión**

Usar la **Sesión 7: ganadora deduplicada (1 trozo por documento)** o la **semántica con código en el prefijo** (ambas con Hit@1 0.929, Hit@3 1.0, MRR 0.964). La deduplicada ofrece la misma calidad con latencia comparable (39.92 ms frente a 42.57 ms) y evita duplicados de trozos del mismo documento, lo que reduce ruido en el top-k. La variante de 500 caracteres con código en el prefijo es ligeramente más rápida (39.67 ms) pero no mejora las métricas; la deduplicada es preferible por su simplicidad y robustez.

El fallo residual E1-R10 (parafrasis) indica que la pregunta es ambigua o difícil de mapear a un único documento; no se puede resolver con la configuración actual sin revisar la formulación de la consulta o el corpus.