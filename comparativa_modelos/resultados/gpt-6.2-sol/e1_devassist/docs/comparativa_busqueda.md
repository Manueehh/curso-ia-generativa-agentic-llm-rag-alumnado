# Comparativa de búsqueda

| Configuración | Hit@1 | Hit@3 | MRR | Fallos en Hit@1 | Fallos en Hit@3 | Latencia media (ms) |
|---|---:|---:|---:|---|---|---:|
| BM25 | 0,786 | 0,857 | 0,839 | E1-R07, E1-R09, E1-R10 | E1-R09, E1-R10 | 1,17 |
| Semántica con `embeddinggemma` | 0,786 | 0,857 | 0,850 | E1-R10, E1-R11, E1-R12 | E1-R10, E1-R11 | 42,42 |
| Híbrida RRF (`k=60`, 20 candidatos) | 0,786 | 0,929 | 0,863 | E1-R09, E1-R10, E1-R11 | E1-R09 | 41,19 |
| Semántica con trozos de 500 caracteres (81 trozos frente a 76) | 0,786 | 0,857 | 0,850 | E1-R10, E1-R11, E1-R12 | E1-R10, E1-R11 | 42,15 |
| Semántica con `bge-m3` | 0,786 | 0,857 | 0,824 | E1-R09, E1-R10, E1-R11 | E1-R09, E1-R11 | 75,61 |
| Híbrida RRF con `bge-m3` | 0,786 | 0,929 | 0,845 | E1-R09, E1-R10, E1-R11 | E1-R09 | 72,88 |
| Semántica con código en el prefijo | 0,929 | 1,000 | 0,964 | E1-R10 | Ninguno | 42,57 |
| Semántica con trozos de 500 caracteres y código en el prefijo | 0,929 | 1,000 | 0,964 | E1-R10 | Ninguno | 39,67 |
| Híbrida RRF con código en el prefijo | 0,857 | 0,929 | 0,911 | E1-R09, E1-R10 | E1-R09 | 39,81 |
| Ganadora deduplicada de la sesión 7 (un trozo por documento) | 0,929 | 1,000 | 0,964 | E1-R10 | Ninguno | 39,92 |

Hit@3 por trozo coincide con Hit@3 en todas las configuraciones.

## Análisis de los fallos

- **Vocabulario en las paráfrasis.** Con BM25, E1-R07 recupera la guía de estilo en segundo lugar, mientras que E1-R09 y E1-R10 dejan fuera de los tres primeros resultados la arquitectura de referencia y la política de seguridad, respectivamente. El patrón es compatible con un desajuste entre el vocabulario de las consultas y el de sus fuentes. La búsqueda semántica con `embeddinggemma` sitúa E1-R07 y E1-R09 en primera posición, aunque vuelve a dejar fuera del top 3 la fuente de E1-R10.
- **Troceado y representación del código.** Al pasar de 76 a 81 trozos con el ajuste a 500 caracteres, se mantienen las métricas de recuperación, los casos fallidos y sus tres primeros resultados. En las dos variantes semánticas sin código en el prefijo, E1-R11 queda fuera del top 3 y E1-R12 recupera la arquitectura en segundo lugar. Al incluir código en el prefijo, ambas consultas pasan a la primera posición en las dos variantes semánticas. La evidencia favorece el cambio de prefijo como explicación de la mejora.
- **Posible ambigüedad en E1-R10.** Es el único fallo de primera posición de las configuraciones semánticas con código en el prefijo, que sí recuperan la política de seguridad entre los tres primeros resultados. En los tops detallados para esta consulta, la guía de estilo aparece siempre en primer lugar. Esto muestra que ambas fuentes compiten en el ranking. Sin el texto de la pregunta y de los trozos recuperados, queda abierta la causa de esa competencia, sea vocabulario compartido o ambigüedad de la consulta.

## Decisión

Usar **búsqueda semántica con trozos de 500 caracteres y código en el prefijo**. Comparte los mejores valores medidos de Hit@1 (0,929), Hit@3 (1,000) y MRR (0,964), y tiene la menor latencia media entre las configuraciones empatadas en esas métricas (39,67 ms frente a 39,92 ms de la deduplicada y 42,57 ms de la otra variante semántica con prefijo). La diferencia de 0,25 ms frente a la deduplicada se limita a las medias observadas. BM25 ofrece la menor latencia global (1,17 ms), con dos consultas cuya fuente queda fuera del top 3.