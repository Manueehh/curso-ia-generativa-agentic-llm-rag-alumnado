# docs/checklist_rag.md

| Criterio             | Valor    | Umbral      | ¿Cumple? | Justificación y acciones previstas                                                                                                                                                                                                 |
|----------------------|----------|-------------|----------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Recuperación         | 100.0    | ≥ 85 %      | Sí       | Todos los documentos relevantes fueron recuperados. No hay fallos en la recuperación.                                                                                                                                           |
| Cita correcta        | 78.6     | ≥ 80 %      | No       | La cita correcta está por debajo del umbral. Causa: algunas preguntas no tienen respuestas exactas en la documentación. Acción prevista: revisar y mejorar la precisión de las fuentes para garantizar citaciones correctas.     |
| Abstención correcta  | 100.0    | 100 %       | Sí       | Se abstuvo correctamente de responder preguntas sin fuente. No hay errores en la abstención.                                                                                                                                   |
| Respuesta correcta   | 78.6     | ≥ 80 %      | No       | La respuesta correcta está por debajo del umbral. Causa: algunas preguntas no tienen respuestas claras en la documentación. Acción prevista: revisar y mejorar la calidad de las respuestas basadas en la documentación.         |

**Observaciones:**
- Se identificaron 3 fallos en las respuestas, todas relacionadas con preguntas que no tienen respuestas claras en la documentación.
- Se recomienda revisar la documentación para asegurar que todas las preguntas tengan respuestas precisas y citadas correctamente.