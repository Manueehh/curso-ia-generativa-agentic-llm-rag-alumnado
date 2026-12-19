# Comparativa de Configuraciones de Búsqueda y Decisión Técnica

## Tabla de Métricas por Configuración

| Configuración | Hit@1 | Hit@3 | Hit@3 (trozo) | MRR | Latencia Media (ms) | Fallos Hit@1 | Fallos Hit@3 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| BM25 | 0.643 | 0.929 | 0.857 | 0.774 | 0.17 | E2-R06, E2-R07, E2-R10, E2-R11, E2-R12 | E2-R06 |
| Semántica (`embeddinggemma`) | 0.786 | 1.0 | 1.0 | 0.893 | 39.14 | E2-R10, E2-R11, E2-R13 | - |
| Híbrida RRF (k=60, 20 candidatos) | 0.786 | 0.929 | 0.929 | 0.863 | 38.81 | E2-R06, E2-R10, E2-R12 | E2-R06 |
| Semántica con trozos de 500 caracteres | 0.857 | 1.0 | 1.0 | 0.929 | 37.97 | E2-R10, E2-R13 | - |
| Híbrida RRF (k=10, 10 candidatos) | 0.786 | 0.929 | 0.929 | 0.863 | 40.81 | E2-R06, E2-R10, E2-R12 | E2-R06 |
| Híbrida RRF (k=60, 5 candidatos) | 0.786 | 1.0 | 1.0 | 0.881 | 38.48 | E2-R06, E2-R10, E2-R12 | - |
| Mejora: Semántica con código en prefijo | 0.857 | 1.0 | 1.0 | 0.929 | 37.92 | E2-R10, E2-R11 | - |
| **Mejora: Semántica 500 chars + código** | **0.929** | **1.0** | **1.0** | **0.964** | **36.92** | E2-R10 | - |
| Mejora: Híbrida RRF + código en prefijo | 0.714 | 0.929 | 0.929 | 0.827 | 40.19 | E2-R06, E2-R07, E2-R10, E2-R12 | E2-R06 |
| **Sesión 7: Ganadora deduplicada** | **0.929** | **1.0** | **1.0** | **0.964** | **36.69** | E2-R10 | - |

## Análisis de Fallos

Los errores identificados en las configuraciones se clasifican en dos tipos principales según la fuente y la naturaleza de la pregunta:

1.  **Fallos por Paráfrasis (E2-R06, E2-R07, E2-R10):**
    *   **Fuente:** `06_politica_infraestructura_cloud.md` y `08_procedimiento_gestion_cambios.md`.
    *   **Causa:** Las preguntas utilizan vocabulario diferente al presente en los documentos de referencia. Las configuraciones puramente basadas en palabras clave (BM25) y algunas variantes híbridas fallan al no captar la similitud semántica.
    *   **Observación:** La configuración "Semántica con trozos de 500 caracteres" y las mejoras con código en el prefijo reducen estos fallos, pero E2-R10 persiste como fallo único en las mejores configuraciones, sugiriendo una ambigüedad o una paráfrasis extrema que requiere contexto adicional o una política de fallback específica.

2.  **Fallos por Código/Estructura (E2-R11, E2-R12, E2-R13):**
    *   **Fuente:** `07_catalogo_modulos_terraform.md` y `06_politica_infraestructura_cloud.md`.
    *   **Causa:** Las preguntas hacen referencia a bloques de código o estructuras específicas. BM25 tiende a mezclar resultados con documentos de política general o guías de estilo (ej. `04_guia_estilo_python.md`) debido a la coincidencia de términos técnicos genéricos.
    *   **Observación:** La inclusión de código en el prefijo y el troceado optimizado (500 caracteres) mejoran la precisión, eliminando fallos como E2-R11 y E2-R12 en las configuraciones finales.

3.  **Impacto del Troceado y Deduplicación:**
    *   El aumento de trozos de 76 a 81 (con 500 caracteres) mejora la recuperación semántica sin penalizar significativamente la latencia.
    *   La deduplicación (1 trozo por documento) mantiene las métricas óptimas (Hit@1: 0.929, MRR: 0.964) y reduce la latencia al mínimo (36.69 ms), eliminando ruido por duplicados.

## Decisión Justificada

**Configuración Seleccionada:** `Sesión 7: ganadora deduplicada (1 trozo por documento)`

**Justificación basada en datos:**

1.  **Máxima Precisión:** Alcanza el **Hit@1 más alto (0.929)** y el **MRR más alto (0.964)** junto con la variante "Semántica 500 caracteres con código en el prefijo". Sin embargo, supera a esta última en latencia.
2.  **Cobertura Total (Hit@3):** Garantiza **Hit@3 = 1.0** y **Hit@3 (trozo) = 1.0**, asegurando que la respuesta correcta esté siempre entre las tres primeras opciones, independientemente del trozo.
3.  **Eficiencia Operativa:** Presenta la **menor latencia media (36.69 ms)** de todas las configuraciones con alta precisión, superando incluso a la variante con código en el prefijo (36.92 ms) y a la semántica básica (39.14 ms).
4.  **Robustez:** Solo falla en un caso (E2-R10, paráfrasis), lo cual es consistente con las mejores configuraciones semánticas. No presenta fallos en Hit@3, lo que indica una alta fiabilidad en la recuperación de contexto.
5.  **Optimización de Recursos:** La deduplicación reduce la carga de procesamiento y almacenamiento de trozos sin sacrificar precisión, alineándose con los objetivos de eficiencia de InfraPilot.

Esta configuración equilibra óptimamente precisión, velocidad y estabilidad, siendo la más adecuada para la producción.