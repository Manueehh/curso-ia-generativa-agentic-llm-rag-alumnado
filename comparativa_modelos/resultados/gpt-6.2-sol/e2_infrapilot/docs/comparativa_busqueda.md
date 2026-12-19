# Comparativa de búsqueda de InfraPilot

| Configuración | Hit@1 | Hit@3 | Hit@3 por trozo | MRR | Fallos en Hit@1 | Fallos en Hit@3 | Latencia media (ms) |
|---|---:|---:|---:|---:|---|---|---:|
| BM25 | 0,643 | 0,929 | 0,857 | 0,774 | E2-R06, E2-R07, E2-R10, E2-R11, E2-R12 | E2-R06 | 0,17 |
| Semántica (`embeddinggemma`) | 0,786 | 1,000 | 1,000 | 0,893 | E2-R10, E2-R11, E2-R13 | — | 39,14 |
| Híbrida RRF (`k=60`, 20 candidatos) | 0,786 | 0,929 | 0,929 | 0,863 | E2-R06, E2-R10, E2-R12 | E2-R06 | 38,81 |
| Semántica con trozos de 500 caracteres (81 trozos frente a 76) | 0,857 | 1,000 | 1,000 | 0,929 | E2-R10, E2-R13 | — | 37,97 |
| Híbrida RRF (`k=10`, 10 candidatos) | 0,786 | 0,929 | 0,929 | 0,863 | E2-R06, E2-R10, E2-R12 | E2-R06 | 40,81 |
| Híbrida RRF (`k=60`, 5 candidatos) | 0,786 | 1,000 | 1,000 | 0,881 | E2-R06, E2-R10, E2-R12 | — | 38,48 |
| Semántica con código en el prefijo | 0,857 | 1,000 | 1,000 | 0,929 | E2-R10, E2-R11 | — | 37,92 |
| Semántica con trozos de 500 caracteres y código en el prefijo | 0,929 | 1,000 | 1,000 | 0,964 | E2-R10 | — | 36,92 |
| Semántica con trozos de 500 caracteres y código en el prefijo, deduplicada a un trozo por documento (sesión 7) | 0,929 | 1,000 | 1,000 | 0,964 | E2-R10 | — | 36,69 |

### Análisis de fallos

- **Vocabulario y paráfrasis.** BM25 deja fuera de los tres primeros resultados la política de infraestructura cloud en E2-R06 y la coloca segunda en E2-R07. La búsqueda semántica base recupera ambas en primera posición, un patrón compatible con diferencias de vocabulario entre las consultas y la política. En E2-R06, las híbridas de 20 y 10 candidatos también dejan la fuente fuera del trío, mientras que la de 5 candidatos la recupera dentro de él.
- **Troceado y códigos.** En la búsqueda semántica, los trozos de 500 caracteres corrigen el fallo de primera posición de E2-R11, una consulta por código, y elevan el Hit@1 de 0,786 a 0,857. E2-R13 sigue fallando en primera posición con ese cambio, pero se corrige al añadir el código al prefijo. Las dos modificaciones juntas resuelven ambos casos. El efecto del prefijo depende del método de búsqueda. En la variante híbrida medida con prefijo, el Hit@1 baja a 0,714 frente al 0,786 de la híbrida de 20 candidatos sin prefijo.
- **Posible ambigüedad.** E2-R10 es una paráfrasis y el único fallo de primera posición de la configuración elegida. En la semántica base y en la variante de 500 caracteres, el procedimiento de incidencias aparece primero y el procedimiento de gestión de cambios, que es la fuente esperada, aparece segundo. El patrón apunta a un posible solapamiento entre ambos temas. Sin el texto de la consulta, queda abierta la cuestión de si la pregunta era ambigua.

### Decisión

Usar **búsqueda semántica con `embeddinggemma`, trozos de 500 caracteres, código en el prefijo y un trozo por documento**, y entregar los tres primeros resultados al asistente. Esta configuración comparte los mejores valores medidos de Hit@1 (0,929) y MRR (0,964), y recupera tanto el documento como el trozo esperado entre los tres primeros en todos los casos evaluados, incluido E2-R10.

La deduplicación conserva las métricas de recuperación de la misma configuración sin deduplicar y permite que cada resultado proceda de un documento distinto. Su latencia media observada fue de 36,69 ms frente a 36,92 ms sin deduplicación. BM25 obtuvo la menor latencia media (0,17 ms), con un Hit@3 por trozo de 0,857 frente al 1,000 de la configuración elegida. Para InfraPilot, prima recuperar el pasaje que respalda la respuesta dentro de los tres resultados que recibe el asistente.