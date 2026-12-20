# Comparativa de Configuraciones de Búsqueda

| Configuración | Hit@1 | Hit@3 | MRR | Fallos | Latencia Media (ms) |
|---------------|--------|--------|-----|--------|---------------------|
| BM25 | 0.643 | 0.929 | 0.774 | 5 | 0.17 |
| Semántica (`embeddinggemma`) | 0.786 | 1.0 | 0.893 | 3 | 39.14 |
| Híbrida RRF (k=60, 20 candidatos) | 0.786 | 0.929 | 0.863 | 3 | 38.81 |
| Semántica con trozos de 500 caracteres (81 trozos frente a 76) | 0.857 | 1.0 | 0.929 | 2 | 37.97 |
| Variante: híbrida RRF k=10, 10 candidatos | 0.786 | 0.929 | 0.863 | 3 | 40.81 |
| Variante: híbrida RRF k=60, 5 candidatos | 0.786 | 1.0 | 0.881 | 3 | 38.48 |
| Mejora: semántica con código en el prefijo | 0.857 | 1.0 | 0.929 | 2 | 37.92 |
| Mejora: semántica 500 caracteres con código en el prefijo | 0.929 | 1.0 | 0.964 | 1 | 36.92 |
| Mejora: híbrida RRF con código en el prefijo | 0.714 | 0.929 | 0.827 | 5 | 40.19 |
| Sesión 7: ganadora deduplicada (1 trozo por documento) | 0.929 | 1.0 | 0.964 | 1 | 36.69 |

## Análisis de Fallos

Los fallos se clasifican por tipo y fuente:

- **Parafrasis**: Se observa en varios casos, especialmente en documentos de política como `06_politica_infraestructura_cloud.md` y `08_procedimiento_gestion_cambios.md`. Indica que el modelo tiene dificultades para reconocer equivalencias semánticas en textos con variaciones de expresión.
- **Código**: Aparece en documentos como `07_catalogo_modulos_terraform.md` y `06_politica_infraestructura_cloud.md`. Sugerencia de que el modelo puede no interpretar adecuadamente el lenguaje técnico o el contexto de código.
- **Vocabulario y troceado**: La mejora con trozos de 500 caracteres y con código en el prefijo reduce los fallos, lo que indica que el contexto y la estructura del texto son relevantes para la precisión.

## Decisión Justificada

La configuración **"Sesión 7: ganadora deduplicada (1 trozo por documento)"** presenta el mejor rendimiento general con un Hit@1 de 0.929, MRR de 0.964 y solo 1 fallo. Además, su latencia media es de 36.69 ms, siendo una de las más bajas. Aunque presenta un número reducido de fallos, su alta precisión y eficiencia la convierten en la opción más adecuada para el sistema de búsqueda.