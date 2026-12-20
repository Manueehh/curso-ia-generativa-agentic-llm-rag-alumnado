# docs/checklist_rag.md

| Criterio | Valor | Umbral | ¿Cumple? |
| :--- | :--- | :--- | :--- |
| Recuperación | 71.4% | ≥ 85% | No |
| Cita correcta | 71.4% | ≥ 80% | No |
| Abstención correcta | 100.0% | 100% | Sí |
| Respuesta correcta | 57.1% | ≥ 80% | No |

### Justificación de Umbrales
*   **Recuperación (≥ 85%):** Garantiza que el sistema localiza la información relevante en la base de conocimientos para responder.
*   **Cita correcta (≥ 80%):** Asegura que la fuente de la información proporcionada sea precisa y corresponda al contenido recuperado.
*   **Abstención correcta (100%):** Obliga al modelo a declarar "no consta" cuando la información no está en los datos, evitando alucinaciones.
*   **Respuesta correcta (≥ 80%):** Mide la precisión de la respuesta final frente a la verdad esperada.

### Análisis de Incumplimientos
*   **Recuperación:** El valor (71.4%) es inferior al umbral. **Causa:** Fallo en la recuperación de fuentes para 3 de las 6 preguntas analizadas. **Acción prevista:** Optimizar la estrategia de búsqueda (chunking o embeddings) para mejorar la relevancia de los fragmentos recuperados.
*   **Cita correcta:** El valor (71.4%) es inferior al umbral. **Causa:** Inconsistencia en la vinculación de la respuesta con la fuente específica. **Acción prevista:** Ajustar el prompt de extracción para forzar la inclusión de citas exactas.
*   **Respuesta correcta:** El valor (57.1%) es significativamente inferior al umbral. **Causa:** El modelo no pudo responder correctamente a 4 de las 6 preguntas (fallos por falta de información o precisión). **Acción prevista:** Mejorar la capacidad de síntesis y la precisión en la extracción de datos específicos de las actas.