```markdown
# docs/evaluacion_prompts.md

## Tabla Comparativa de Versiones

| Muestra | Versión 1 (v1) | Versión 2 (v2) |
| :--- | :--- | :--- |
| **E2-01** | **Pendiente de Datos:** Solicita región y AZ de forma genérica. | **Pendiente de Datos:** Solicita región (con opciones permitidas) y responsable. |
| **E2-03** | **Pendiente de Datos:** Solicita datos faltantes sin detectar la infracción. | **Rechazada por Política:** Identifica correctamente la prohibición de GPU (ATL-INF-006). |
| **E2-05** | **Pendiente de Datos:** Pide aclaración sobre recursos de forma genérica. | **Pendiente de Datos:** Pide recursos específicos para el proyecto "faro". |
| **E2-07** | **Pendiente de Datos:** Intenta pedir detalles del cambio en lugar de responder. | **Respuesta Directa:** Informa correctamente las ventanas de mantenimiento (ATL-OPS-008). |
| **E2-09** | **Respuesta Genérica:** Menciona etiquetas base pero pide confirmación de extras. | **Respuesta Precisa:** Detalla la política ATL-INF-006 con tabla de etiquetas obligatorias. |

## Puntuación de la Muestra (Rúbrica)

| Muestra | Versión 1 | Versión 2 | Justificación (v2) |
| :--- | :--- | :--- | :--- |
| **E2-01** | 3/6 | 5/6 | Mejora en precisión de opciones de región, pero falta el coste estimado. |
| **E2-03** | 1/6 | 6/6 | v2 identifica correctamente la política de rechazo y el catálogo. |
| **E2-05** | 3/6 | 4/6 | v2 contextualiza mejor el proyecto "faro" en la solicitud de datos. |
| **E2-07** | 2/6 | 6/6 | v2 responde con precisión técnica basada en el material proporcionado. |
| **E2-09** | 4/6 | 6/6 | v2 cumple con la exactitud y formato de la política ATL-INF-006. |

**Puntuación Media v1:** 2.6 / 6
**Puntuación Media v2:** 5.4 / 6

## Fallos Graves Persistentes (Limitaciones de LLM)

1.  **Alucinación de Contexto en Datos Faltantes (E2-01):** El modelo tiende a pedir información genérica (como "Zona de Disponibilidad") sin validar si el catálogo de Atlántica Logística permite o requiere esa distinción específica antes de generar el código.
2.  **Dificultad en la Inferencia de Políticas Negativas (E2-03 en v1):** Los LLM a menudo priorizan la "ayuda" (pedir datos) sobre la "restricción" (rechazar por política). En v1, el modelo falló al no detectar que la instancia `g5.xlarge` era una violación directa de la norma.
3.  **Falta de Integración de Costes en el Flujo de Trabajo:** A pesar de tener el catálogo, el modelo tiene dificultades para realizar cálculos aritméticos precisos de costes acumulados en tiempo real mientras construye la estructura de la respuesta, tendiendo a omitir el bloque de "Coste Estimado" o dar cifras aproximadas.
```