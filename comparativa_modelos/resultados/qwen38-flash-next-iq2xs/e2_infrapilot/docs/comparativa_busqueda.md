# Comparativa de Estrategias de Recuperación (RAG)

## 1. Tabla de Configuraciones Medidas

| Configuración | Hit@1 | Hit@3 | MRR | Latencia (ms) | Fallos Hit@1 |
| :--- | :---: | :---: | :---: | :---: | :--- |
| BM25 | 0.643 | 0.929 | 0.774 | 0.17 | E2-R06, E2-R07, E2-R10, E2-R11, E2-R12 |
| Semántica (`embeddinggemma`) | 0.786 | 1.000 | 0.893 | 39.14 | E2-R10, E2-R11, E2-R13 |
| Híbrida RRF (k=60, 20 candidatos) | 0.786 | 0.929 | 0.863 | 38.81 | E2-R06, E2-R10, E2-R12 |
| Semántica (trozos 500 chars) | 0.857 | 1.000 | 0.929 | 37.97 | E2-R10, E2-R13 |
| Híbrida RRF (k=10, 10 candidatos) | 0.786 | 0.929 | 0.863 | 40.81 | E2-R06, E2-R10, E2-R12 |
| Híbrida RRF (k=60, 5 candidatos) | 0.786 | 1.000 | 0.881 | 38.48 | E2-R06, E2-R10, E2-R12 |
| Semántica + código en prefijo | 0.857 | 1.000 | 0.929 | 37.92 | E2-R10, E2-R11 |
| **Semántica 500 chars + código prefijo** | **0.929** | **1.000** | **0.964** | **36.92** | **E2-R10** |
| Híbrida RRF + código en prefijo | 0.714 | 0.929 | 0.827 | 40.19 | E2-R06, E2-R07, E2-R10, E2-R12 |
| **Sesión 7: ganadora deduplicada** | **0.929** | **1.000** | **0.964** | **36.69** | **E2-R10** |

## 2. Análisis de los Fallos

Los fallos persistentes se concentran en tres tipos de consulta, identificables por su ID y fuente:

### A. Vocabulario y Parafraseo (E2-R06, E2-R10)
*   **E2-R06 (Fuente: `06_politica_infraestructura_cloud.md`):** Falla sistemáticamente en BM25 y en todas las variantes híbridas. El sistema recupera el catálogo de Terraform o la arquitectura en lugar de la política. Esto indica una **desconexión léxica**: la pregunta usa términos naturales o parafraseados que no coinciden con las palabras clave exactas de la política, y el componente léxico (BM25) arrastra el ranking hacia documentos con mayor densidad de términos técnicos similares pero incorrectos.
*   **E2-R10 (Fuente: `08_procedimiento_gestion_cambios.md`):** Es el único fallo que persiste en la configuración ganadora. La semántica pura y la híbrida también fallan aquí. El sistema tiende a recuperar `03_politica_uso_ia.md` o `10_procedimiento_incidencias.md`. Esto sugiere una **ambigüedad semántica** o solapamiento temático: los conceptos de "cambio", "procedimiento" y "gestión" son demasiado genéricos y aparecen en múltiples documentos, dificultando la discriminación precisa sin contexto adicional.

### B. Código y Sintaxis (E2-R11, E2-R12, E2-R13)
*   **E2-R11 y E2-R12 (Fuente: `07_catalogo_modulos_terraform.md`):** Fallan en BM25 y en la semántica base. BM25 falla porque el código tiene una estructura léxica distinta a la prosa natural. La semántica base falla porque los *embeddings* pueden diluir la especificidad de los nombres de variables o recursos si el trozo es demasiado grande o carece de contexto.
*   **E2-R13 (Fuente: `06_politica_infraestructura_cloud.md`):** Falla en la semántica base y en la semántica con trozos de 500 caracteres. La recuperación incorrecta del catálogo de Terraform sugiere que el modelo asocia la pregunta (probablemente sobre restricciones o límites técnicos) con el documento que contiene los recursos técnicos, ignorando la restricción normativa.

### C. Impacto del Troceado y Prefijos
*   **Troceado (Chunking):** La reducción del tamaño de los trozos a 500 caracteres mejoró el Hit@1 de 0.786 a 0.857 en la variante semántica. Esto confirma que los trozos más pequeños reducen el "ruido" semántico, permitiendo una representación más densa y precisa del contenido específico.
*   **Prefijos de Código:** Añadir el código o identificador en el prefijo mejoró significativamente el rendimiento en consultas de código (E2-R11, E2-R12) y parafraseo (E2-R06) en la variante semántica, pero **degradó** el rendimiento de la variante híbrida (Hit@1 bajó de 0.786 a 0.714). Esto indica que el prefijo ayuda al modelo vectorial a anclar la búsqueda, pero puede confundir al componente léxico (BM25) si no se ajusta la ponderación.

## 3. Decisión Justificada

**Configuración Elegida:** `Sesión 7: ganadora deduplicada (1 trozo por documento)`
*(Nota: Esta configuración comparte métricas idénticas con "Semántica 500 caracteres con código en el prefijo", pero presenta una latencia ligeramente inferior).*

**Justificación basada en los datos:**

1.  **Precisión Superior (Hit@1 y MRR):** Esta configuración alcanza el **Hit@1 de 0.929** y un **MRR de 0.964**, los valores más altos registrados. Esto significa que en el 93% de los casos, el documento correcto es el primero en la lista, lo cual es crítico para un asistente que debe proponer recursos y validar políticas sin intervención humana inmediata.
2.  **Cobertura Total (Hit@3):** Alcanza un **Hit@3 de 1.000**, garantizando que el documento relevante siempre está presente en los tres primeros resultados. Esto permite al asistente presentar alternativas o confirmar la validez con alta confianza.
3.  **Resolución de Fallos de Código y Parafraseo:**
    *   Elimina los fallos de código (E2-R11, E2-R12, E2-R13) que eran problemáticos en BM25 y semántica base.
    *   Resuelve el fallo de parafraseo E2-R06, que era persistente en todas las variantes híbridas y BM25.
4.  **Latencia Aceptable:** Con **36.69 ms**, es la configuración más rápida entre las de alto rendimiento (superior a la semántica base de 39.14 ms y a las híbridas de ~38-40 ms). La latencia es inferior a 40 ms, lo que es imperceptible para el usuario final en una interacción conversacional.
5.  **Fallo Residual Aceptable:** El único fallo restante es **E2-R10** (parafraseo sobre gestión de cambios). Dado que el Hit@3 es 1.0, el sistema recupera el documento correcto en la segunda o tercera posición. En un flujo de trabajo asistido, esto puede mitigarse presentando los top-3 resultados o mediante una segunda pasada de re-ranking si fuera necesario, pero no invalida la estrategia principal.

**Conclusión:** La estrategia semántica con trozos de 500 caracteres, prefijos de código y deduplicación ofrece el mejor equilibrio entre precisión extrema (Hit@1 > 0.9), cobertura garantizada (Hit@3 = 1.0) y latencia óptima, superando claramente a BM25 y a las variantes híbridas en este corpus específico.