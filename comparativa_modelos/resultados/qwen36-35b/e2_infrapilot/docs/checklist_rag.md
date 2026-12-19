# docs/checklist_rag.md

| Criterio | Valor | Umbral | ¿Cumple? | Justificación del umbral | Causa del incumplimiento (si aplica) | Acción prevista |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Recuperación de hitos | 100.0 % | ≥ 85 % | Sí | Garantiza que el sistema recupera al menos el 85 % de los documentos relevantes necesarios para responder. | No aplica | No aplica |
| Respuesta correcta | 92.9 % | ≥ 80 % | Sí | Asegura que más del 80 % de las respuestas generadas son factualmente correctas según la fuente. | No aplica | No aplica |
| Cita correcta | 85.7 % | ≥ 80 % | Sí | Valida que el 80 % de las afirmaciones están respaldadas por citas precisas a la documentación. | No aplica | No aplica |
| Abstención correcta | 100.0 % | 100 % | Sí | Obliga al sistema a abstenerse de responder cuando no tiene información, evitando alucinaciones. | No aplica | No aplica |
| Precisión en políticas de seguridad (Puerto 22) | Fallo detectado | 100 % | No | La política ATL-INF-006 prohíbe explícitamente abrir puertos de administración (22, 3389) a Internet. El modelo falló al indicar que "no consta en la documentación". | El modelo no identificó la restricción específica de la política ATL-INF-006 sobre puertos de administración. | Revisar y ajustar el prompt o los chunks de la política ATL-INF-006 para asegurar que la restricción de puertos 22 y 3389 es destacada y recuperable. |