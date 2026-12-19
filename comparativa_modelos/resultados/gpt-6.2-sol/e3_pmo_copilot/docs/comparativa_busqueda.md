# Comparativa de búsqueda

## Resultados

Hit@3 mide si la fuente esperada aparece entre los tres primeros resultados. Hit@3 de trozo mide si entre esos resultados aparece el fragmento esperado. Los fallos de la tabla corresponden a la recuperación de la fuente.

| Configuración | Hit@1 | Hit@3 | Hit@3 de trozo | MRR | Fallos Hit@1 | Fallos Hit@3 | Latencia media (ms) |
|---|---:|---:|---:|---:|---|---|---:|
| BM25 | 0,786 | 0,929 | 0,929 | 0,845 | E3-R06, E3-R09, E3-R10 | E3-R09 | 0,24 |
| Semántica (`embeddinggemma`) | 0,643 | 0,786 | 0,714 | 0,750 | E3-R05, E3-R10, E3-R11, E3-R13, E3-R14 | E3-R10, E3-R11, E3-R14 | 54,79 |
| Híbrida RRF (`k=60`, 20 candidatos) | 0,643 | 1,000 | 0,929 | 0,809 | E3-R05, E3-R06, E3-R09, E3-R10, E3-R11 | — | 51,57 |
| Semántica con trozos de 500 caracteres (106 frente a 95) | 0,714 | 0,857 | 0,857 | 0,802 | E3-R05, E3-R10, E3-R13, E3-R14 | E3-R05, E3-R14 | 50,21 |
| Híbrida + reordenación con LLM (8 candidatos) | 0,714 | 0,929 | 0,857 | 0,839 | E3-R04, E3-R09, E3-R10, E3-R13 | E3-R09 | 24 652,62 |
| Semántica + reordenación con LLM (8 candidatos) | 0,571 | 0,786 | 0,786 | 0,714 | E3-R05, E3-R06, E3-R09, E3-R10, E3-R11, E3-R14 | E3-R05, E3-R09, E3-R10 | 20 480,70 |
| Semántica con código en el prefijo | 0,643 | 0,857 | 0,714 | 0,754 | E3-R05, E3-R10, E3-R11, E3-R13, E3-R14 | E3-R10, E3-R14 | 41,31 |
| Semántica con trozos de 500 caracteres y código en el prefijo | 0,714 | 0,857 | 0,857 | 0,792 | E3-R05, E3-R10, E3-R13, E3-R14 | E3-R05, E3-R14 | 39,80 |
| Híbrida RRF con código en el prefijo | 0,714 | 1,000 | 0,929 | 0,845 | E3-R05, E3-R09, E3-R10, E3-R14 | — | 41,26 |
| Sesión 7: híbrida RRF con código en el prefijo y un trozo por documento | 0,714 | 1,000 | 1,000 | 0,845 | E3-R05, E3-R09, E3-R10, E3-R14 | — | 45,78 |
| Sesión 7: híbrida con prefijo y actas por párrafos (102 trozos) | 0,643 | 0,929 | 0,929 | 0,804 | E3-R05, E3-R06, E3-R09, E3-R10, E3-R14 | E3-R05 | 48,21 |
| Sesión 7: híbrida con prefijo, actas por párrafos y un trozo por documento | 0,643 | 0,929 | 0,929 | 0,804 | E3-R05, E3-R06, E3-R09, E3-R10, E3-R14 | E3-R05 | 39,39 |
| Sesión 7: configuración anterior + reordenación con `gemma3:4b` | 0,643 | 0,857 | 0,857 | 0,774 | E3-R01, E3-R06, E3-R08, E3-R13, E3-R14 | E3-R08, E3-R14 | 21 834,93 |
| Sesión 7: reordenación selectiva con `granite4:micro` (8 consultas ambiguas) | 0,857 | 0,929 | 0,929 | 0,911 | E3-R06, E3-R10 | E3-R06 | 10 219,31 |
| Sesión 7: reordenación selectiva con `gemma3:4b` (8 consultas ambiguas) | 0,786 | 1,000 | 0,929 | 0,869 | E3-R06, E3-R13, E3-R14 | — | 1 683,56 |

## Análisis de fallos

- **Vocabulario y paráfrasis.** BM25 deja fuera del top 3 el acta del 10 de noviembre en E3-R09. Devuelve documentos de seguridad, onboarding y uso de IA. La híbrida RRF recupera el acta en tercer lugar. En E3-R06, la metodología de proyectos pasa del tercer puesto con BM25 al segundo con RRF, por detrás de la política de uso de IA. El patrón apunta a competencia entre documentos temáticamente próximos ante consultas parafraseadas.
- **Códigos.** La semántica base deja fuera del top 3 las fuentes esperadas de E3-R11 y E3-R14 y sitúa la de E3-R13 en segundo lugar. Añadir el código al prefijo recupera E3-R11 entre los tres primeros y eleva Hit@3 de 0,786 a 0,857. E3-R14 sigue fuera y Hit@3 de trozo se mantiene en 0,714. El prefijo ayuda a recuperar la fuente en un caso documentado, con un efecto limitado sobre el conjunto.
- **Troceado.** Con semántica, los trozos de 500 caracteres elevan Hit@3 de trozo de 0,714 a 0,857. En E3-R05, una consulta literal, el acta correcta pasa de la tercera posición a quedar fuera del top 3. Las dos primeras posiciones siguen ocupadas por la política de infraestructura cloud y el catálogo de módulos Terraform. El cambio de troceado altera la recuperación de esa consulta, que ya presentaba competencia de otros documentos. En la híbrida con prefijo, limitar la salida a un trozo por documento eleva Hit@3 de trozo de 0,929 a 1,000 y mantiene Hit@3 de fuente en 1,000. Con actas divididas por párrafos, E3-R05 queda fuera del top 3 tanto con deduplicación como sin ella.
- **Posible ambigüedad entre fuentes.** En E3-R10, BM25 y la híbrida RRF sitúan el acta del 17 de noviembre por delante de la del 24, que es la fuente esperada. La confusión es compatible con una referencia temporal insuficiente en la pregunta o con actas de contenido parecido. Los resultados aportados carecen del texto de la consulta y de los fragmentos recuperados, por lo que la causa queda abierta.

## Decisión

Usar **la híbrida RRF con código en el prefijo y un trozo por documento**, con los tres primeros resultados como contexto para el asistente. Es la única configuración medida que alcanza **1,000 tanto en Hit@3 de fuente como en Hit@3 de trozo**, con un MRR de 0,845 y una latencia media de 45,78 ms. La deduplicación añade 4,52 ms frente a la misma híbrida con prefijo y eleva la cobertura de fragmentos de 0,929 a 1,000.

BM25 ofrece un Hit@1 superior (0,786 frente a 0,714) y una latencia media de 0,24 ms, aunque pierde la fuente de E3-R09 en el top 3. La reordenación selectiva con `gemma3:4b` también mejora Hit@1 a 0,786 y MRR a 0,869, con Hit@3 de trozo de 0,929 y una latencia media de 1 683,56 ms. `granite4:micro` logra los mejores Hit@1 (0,857) y MRR (0,911), pero pierde la fuente de E3-R06 entre los tres primeros y tarda 10 219,31 ms de media. Para redactar acciones e informes con fuentes, se prioriza que el fragmento esperado esté disponible en el contexto. La configuración elegida aún lo puede entregar con la fuente en segunda o tercera posición cuando falla el primer puesto, como ocurre en E3-R05, E3-R09, E3-R10 y E3-R14.