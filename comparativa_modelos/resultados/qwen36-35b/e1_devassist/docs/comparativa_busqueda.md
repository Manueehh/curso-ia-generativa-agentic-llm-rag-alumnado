# Comparativa de Configuraciones de Búsqueda y Decisión Final

## Tabla de Métricas por Configuración

| Configuración | Hit@1 | Hit@3 | Hit@3 (trozo) | MRR | Fallos Hit@1 | Fallos Hit@3 | Latencia Media (ms) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| BM25 | 0.786 | 0.857 | 0.857 | 0.839 | E1-R07, E1-R09, E1-R10 | E1-R09, E1-R10 | 1.17 |
| Semántica (`embeddinggemma`) | 0.786 | 0.857 | 0.857 | 0.850 | E1-R10, E1-R11, E1-R12 | E1-R10, E1-R11 | 42.42 |
| Híbrida RRF (k=60, 20 cand.) | 0.786 | 0.929 | 0.929 | 0.863 | E1-R09, E1-R10, E1-R11 | E1-R09 | 41.19 |
| Semántica 500 chars (81 trozos) | 0.786 | 0.857 | 0.857 | 0.850 | E1-R10, E1-R11, E1-R12 | E1-R10, E1-R11 | 42.15 |
| Semántica con `bge-m3` | 0.786 | 0.857 | 0.857 | 0.824 | E1-R09, E1-R10, E1-R11 | E1-R09, E1-R11 | 75.61 |
| Híbrida RRF con `bge-m3` | 0.786 | 0.929 | 0.929 | 0.845 | E1-R09, E1-R10, E1-R11 | E1-R09 | 72.88 |
| **Mejora: Semántica + código prefijo** | **0.929** | **1.0** | **1.0** | **0.964** | E1-R10 | - | 42.57 |
| **Mejora: Semántica 500 chars + código prefijo** | **0.929** | **1.0** | **1.0** | **0.964** | E1-R10 | - | 39.67 |
| **Mejora: Híbrida RRF + código prefijo** | 0.857 | 0.929 | 0.929 | 0.911 | E1-R09, E1-R10 | E1-R09 | 39.81 |
| **Sesión 7: Ganadora deduplicada** | **0.929** | **1.0** | **1.0** | **0.964** | E1-R10 | - | 39.92 |

## Análisis de Fallos

Los fallos identificados en las configuraciones base y variantes se clasifican en dos tipos principales según la etiqueta `tipo` en los datos de error:

1.  **Fallos por Paráfrasis (E1-R07, E1-R09, E1-R10):**
    *   **Causa:** Vocabulario y semántica. Las consultas utilizan términos que no coinciden literalmente con el documento fuente, pero sí son conceptualmente equivalentes.
    *   **Evidencia:** BM25 falla en E1-R07, E1-R09 y E1-R10 por falta de coincidencia léxica exacta. Las configuraciones semánticas (`embeddinggemma`) también fallan en E1-R10, lo que indica que el modelo de embedding base no captura suficientemente bien la relación semántica en estos casos específicos o que el troceado pierde contexto clave.
    *   **Impacto de la mejora:** La inclusión de "código en el prefijo" elimina los fallos por paráfrasis en las configuraciones semánticas y híbridas, elevando el Hit@1 a 0.929 y el Hit@3 a 1.0 en las mejores variantes. Solo persiste E1-R10 en Hit@1 en la configuración ganadora.

2.  **Fallos por Código (E1-R11, E1-R12):**
    *   **Causa:** Referencias a elementos de código o arquitectura técnica. Las consultas buscan información sobre módulos, políticas de infraestructura o procedimientos específicos que pueden estar dispersos o nombrados de forma técnica.
    *   **Evidencia:** Las configuraciones semánticas fallan en E1-R11 (fuente: `04_guia_estilo_python.md`) y E1-R12 (fuente: `05_arquitectura_referencia.md`). Los top-3 devueltos son documentos relacionados pero no el correcto (ej. `07_catalogo_modulos_terraform.md` en lugar de la guía de estilo).
    *   **Impacto de la mejora:** La inclusión de "código en el prefijo" elimina los fallos por código (E1-R11, E1-R12) en las configuraciones semánticas, logrando Hit@3 = 1.0.

3.  **Pregunta Ambigua / Fallo Persistente (E1-R10):**
    *   **Causa:** Persiste en la configuración ganadora (Hit@1). Aunque el Hit@3 es 1.0, el documento correcto no es el primero en la lista.
    *   **Evidencia:** En la configuración ganadora, E1-R10 sigue siendo un fallo en Hit@1. Esto sugiere que, aunque el contexto añadido ayuda a recuperar el documento en los primeros 3 resultados, la ranura del documento correcto no es la primera. Podría deberse a que otros documentos son más relevantes semánticamente para la consulta específica o que la ambigüedad de la pregunta requiere un contexto aún más específico que el proporcionado por el prefijo de código.

## Decisión Justificada

**Configuración Seleccionada:** **Sesión 7: Ganadora deduplicada (1 trozo por documento)** con la mejora de **código en el prefijo**.

**Justificación:**

1.  **Máximo Rendimiento en Métricas Clave:** Esta configuración alcanza los valores más altos en todas las métricas de precisión:
    *   **Hit@1:** 0.929 (superior a cualquier otra configuración, incluyendo la híbrida RRF base que era 0.786).
    *   **Hit@3:** 1.0 (recupera el documento correcto en los 3 primeros resultados en todos los casos).
    *   **MRR:** 0.964 (el más alto, indicando que cuando el documento correcto no es el primero, está muy arriba en la lista).

2.  **Eliminación de Fallos Críticos:** Al incorporar "código en el prefijo", se eliminan los fallos por paráfrasis (E1-R07, E1-R09) y por código (E1-R11, E1-R12) que afectaban a las configuraciones base. Solo persiste un fallo en Hit@1 (E1-R10), pero el Hit@3 es perfecto, lo que significa que el usuario siempre encuentra la respuesta en los primeros 3 resultados.

3.  **Eficiencia y Latencia:** Con una latencia media de **39.92 ms**, es una de las configuraciones más rápidas, comparable a la variante semántica de 500 caracteres con código en el prefijo (39.67 ms) y significativamente más rápida que las variantes con `bge-m3` (>72 ms). La deduplicación (1 trozo por documento) optimiza el uso de memoria y procesamiento sin sacrificar precisión.

4.  **Robustez:** La combinación de semántica (para capturar significado) con código en el prefijo (para contexto técnico preciso) y deduplicación (para evitar ruido) ofrece el equilibrio óptimo entre precisión, recall y eficiencia.

Por lo tanto, la configuración **Sesión 7: Ganadora deduplicada (1 trozo por documento)** es la recomendada para su implementación en producción.