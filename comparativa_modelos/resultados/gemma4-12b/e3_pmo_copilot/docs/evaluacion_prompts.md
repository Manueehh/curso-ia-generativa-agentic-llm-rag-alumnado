```markdown
# docs/evaluacion_prompts.md

## Tabla Comparativa de Versiones

| Muestra | Versión 1 (v1) | Versión 2 (v2) |
| :--- | :--- | :--- |
| **E3-01** | Fallo crítico: Solicita datos en lugar de procesar la información disponible. | Éxito: Resume con precisión y extrae datos específicos. |
| **E3-03** | Fallo de formato: Omite criterios Gherkin y estimación. | Éxito: Cumple estructura completa y formato técnico. |
| **E3-05** | Fallo de fundamento: Inventa reglas generales sin citar fuente. | Éxito: Cita sección específica de la metodología. |
| **E3-07** | Fallo de capacidad: No accede a la información proporcionada. | Éxito: Extrae dato exacto con referencia a la fuente. |
| **E3-09** | Éxito parcial: Identifica restricción pero no cita fuente del acta. | Éxito: Identifica restricción y solicita confirmación. |

## Puntuación según Rúbrica

| ID | Versión 1 | Justificación v1 | Versión 2 | Justificación v2 |
| :--- | :--- | :--- | :--- | :--- |
| **E3-01** | 0 | Inventa necesidad de datos externos; no procesa el contexto. | 2 | Exactitud y fundamento perfectos. |
| **E3-03** | 1 | Identifica acción pero omite criterios y estimación. | 2 | Cumple estructura de historia de usuario estándar. |
| **E3-05** | 1 | Menciona acta pero no cita sección específica. | 2 | Cita sección exacta de la metodología. |
| **E3-07** | 0 | No extrae datos del material facilitado. | 2 | Extrae dato exacto con referencia a fuente. |
| **E3-09** | 1 | No cita el acta como fuente del estado pendiente. | 2 | Cumple prudencia y formato técnico. |

## Fallos más graves persistentes

1.  **Alucinación de Necesidad (Context Window Awareness):** En v1, el modelo falla al no reconocer que la información ya está en el contexto (E3-01, E3-07), solicitando datos externos. Esto es una limitación común donde el modelo prioriza la "cortesía" de pedir datos sobre la ejecución de la tarea con el material disponible.
2.  **Falta de Citación de Fuentes (Grounding):** En v1, aunque identifica acciones, no vincula el dato con el punto exacto del documento (E3-05, E3-09). Los LLM a menudo resumen la intención pero pierden la trazabilidad necesaria para una PMO si no se fuerzan a citar coordenadas específicas.
3.  **Inconsistencia en el Formato Estructural:** En v1, la omisión de componentes obligatorios (Criterios Gherkin en E3-03) demuestra una debilidad en el seguimiento de instrucciones complejas de formato cuando se mezclan con la generación de contenido creativo.
```