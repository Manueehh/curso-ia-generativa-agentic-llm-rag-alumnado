# docs/checklist_rag.md

| Criterio | Valor | Umbral | ¿Cumple? |
| :--- | :--- | :--- | :--- |
| Recuperación (Hit Rate) | 100.0 % | ≥ 85 % | Sí |
| Cita correcta | 92.9 % | ≥ 80 % | Sí |
| Abstención correcta | 100.0 % | 100 % | Sí |
| Respuesta correcta | 92.9 % | ≥ 80 % | Sí |

**Justificación de umbrales:**
Los umbrales establecidos por el curso garantizan la fiabilidad del sistema R2 · InfraPilot. Una recuperación ≥ 85 % asegura que la mayoría de las consultas encuentran contexto relevante. La cita correcta ≥ 80 % y la respuesta correcta ≥ 80 % validan la precisión factual y la trazabilidad de la información generada. La abstención correcta al 100 % es crítica para evitar alucinaciones en contextos de infraestructura, asegurando que el sistema no invente datos cuando la información no está disponible.

**Análisis de fallos:**
Todos los criterios superan los umbrales mínimos definidos. No hay incumplimientos que requieran acciones correctivas inmediatas según la métrica global.

*Nota técnica sobre el fallo registrado:*
Aunque la métrica global de "Respuesta correcta" (92.9 %) cumple el umbral, existe un caso específico de abstención incorrecta en la pregunta sobre la política ATL-INF-006 (puerto 22). El sistema recuperó la fuente pero respondió "No consta en la documentación" en lugar de aplicar la restricción explícita.
*   **Causa probable:** Fallo en la extracción de la restricción negativa o en la lógica de razonamiento sobre permisos explícitos vs. implícitos en el fragmento recuperado.
*   **Acción prevista:** Revisar el prompt de extracción para priorizar restricciones de seguridad explícitas (ej. "no se abren") y añadir una regla de negocio que impida la abstención si la fuente contiene una prohibición directa, aunque no sea una afirmación positiva de permiso.