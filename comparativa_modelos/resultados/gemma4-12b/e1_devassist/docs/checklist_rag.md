# docs/checklist_rag.md

| Criterio | Valor | Umbral | ¿Cumple? |
| :--- | :--- | :--- | :--- |
| Recuperación | 92.9% | ≥ 85% | Sí |
| Cita correcta | 92.9% | ≥ 80% | Sí |
| Abstención correcta | 100.0% | 100% | Sí |
| Respuesta correcta | 85.7% | ≥ 80% | Sí |

### Justificación de Umbrales
Los umbrales se basan en los estándares establecidos por el curso para asegurar la fiabilidad del sistema RAG:
*   **Recuperación (≥ 85%):** Garantiza que el sistema localiza la información relevante en el repositorio.
*   **Cita correcta (≥ 80%):** Asegura que la fuente atribuida corresponde realmente al contenido recuperado.
*   **Abstención correcta (100%):** Obliga al modelo a declarar que no sabe si la información no está en la documentación, evitando alucinaciones.
*   **Respuesta correcta (≥ 80%):** Valida que la respuesta final sea precisa y útil para el equipo de Desarrollo.

### Análisis de Fallos
| Criterio | Causa | Acción prevista |
| :--- | :--- | :--- |
| Respuesta correcta | La pregunta sobre las reglas de ruff (ATL-DES-004) no consta en la documentación (fuente no recuperada). | Incluir las reglas específicas de ATL-DES-004 en la documentación de referencia para mejorar la recuperación. |