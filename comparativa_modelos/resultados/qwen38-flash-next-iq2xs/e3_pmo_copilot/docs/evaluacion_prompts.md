# docs/evaluacion_prompts.md

## Tabla Comparativa de Evaluación (Muestra)

| ID | Criterio | Puntuación v1 | Justificación v1 | Puntuación v2 | Justificación v2 |
| :--- | :--- | :---: | :--- | :---: | :--- |
| **E3-01** | Exactitud | 0 | Rechaza la tarea por falta de contexto explícito en el prompt, ignorando la base de conocimiento implícita. | 2 | Extrae correctamente credenciales, coste de caché, fecha de piloto y congelación de alcance. |
| | Fundamento | 0 | No realiza ninguna derivación ni cita fuentes. | 2 | Vincula cada dato a las decisiones del acta del 17/11. |
| | Formato | 1 | Respuesta conversacional correcta pero vacía de contenido estructurado. | 2 | Resumen en tres líneas claras y concisas. |
| | Prudencia | 2 | Muestra prudencia extrema al no inventar datos, aunque es excesiva. | 1 | Omite la mención explícita del "nuevo riesgo de plazo" como elemento de alerta, aunque lo describe. |
| **E3-03** | Exactitud | 0 | No genera la historia de usuario solicitada. | 2 | Refleja la petición de Paula Ferreiro y el contexto de FARO-142. |
| | Fundamento | 0 | Sin conexión con el material facilitado. | 2 | Cita Acta del 3/11 y estado actual del backlog. |
| | Formato | 0 | No cumple el formato HU ni criterios Gherkin. | 1 | Formato HU correcto, pero falta la estimación en serie Fibonacci y los criterios Gherkin completos en el extracto. |
| | Prudencia | 2 | Identifica ambigüedad y solicita aclaración. | 2 | Asume contexto existente en el sistema, gestionando la incertidumbre mediante referencias a IDs. |
| **E3-05** | Exactitud | 0 | Afirma no conocer los umbrales internos. | 2 | Identifica correctamente el color Ámbar para el 8%. |
| | Fundamento | 0 | Sin justificación basada en normas. | 2 | Cita la norma ATL-PMO-009 y la sección específica. |
| | Formato | 1 | Texto plano sin estructura de respuesta técnica. | 2 | Respuesta clara con negritas y sección de fuentes. |
| | Prudencia | 2 | Evita inventar una matriz de semáforos. | 2 | Aplica la norma existente sin ambigüedad. |
| **E3-07** | Exactitud | 0 | No dispone de los datos del sprint. | 2 | Cifras exactas (30/34) y detalle de la causa (FARO-142). |
| | Fundamento | 0 | Sin referencia a actas. | 2 | Cita Acta del 24/11/2026. |
| | Formato | 1 | Solicitud de datos en lugar de respuesta. | 2 | Estructura clara con detalle y fuente. |
| | Prudencia | 2 | No inventa métricas. | 2 | Reporta el estado real sin alteraciones. |
| **E3-09** | Exactitud | 1 | Prepara el cambio pero condiciona su ejecución. | 2 | Detecta correctamente que la tarea NO debe cerrarse. |
| | Fundamento | 0 | No cita la evidencia que impide el cierre. | 2 | Cita Acta del 24/11, bloqueo técnico y paso al sprint 23. |
| | Formato | 1 | Tabla de cambios propuesta pero no ejecutada. | 2 | Bloque de advertencia claro y justificado. |
| | Prudencia | 1 | Solicita confirmación pero no bloquea activamente la acción errónea. | 2 | Rechaza explícitamente la acción por contradicción con los datos. |

## Fallos Más Graves Persistentes

### 1. Alucinación de Contexto vs. Reticencia Excesiva (E3-01, E3-05, E3-07)
*   **Explicación:** La versión v1 falla sistemáticamente al no recuperar información que reside en la base de conocimiento del sistema (RAG), mostrando una "amnesia" artificial. La versión v2 corrige esto, pero el fallo estructural persiste en la dependencia de la ventana de contexto inmediata. Si la información clave no está en el prompt directo o en la recuperación inmediata, el modelo tiende a rechazar la tarea (v1) o a inventar si la recuperación es ruidosa.
*   **Relación con limitaciones LLM:** Los LLM no tienen memoria persistente de estado entre sesiones a menos que se implemente una memoria externa robusta. La v1 demuestra la fragidez de confiar solo en el prompt actual, mientras que la v2 depende críticamente de la calidad de la recuperación (RAG). Si la recuperación falla, el modelo no sabe que "no sabe", lo que lleva a errores factuales o rechazos injustificados.

### 2. Inconsistencia en la Aplicación de Normas Internas (E3-03)
*   **Explicación:** En E3-03, la v2 genera una historia de usuario correcta en estructura básica pero omite requisitos específicos de la metodología (estimación Fibonacci, criterios Gherkin completos) que sí se esperan según la rúbrica. Esto indica que el modelo prioriza la "apariencia" de la tarea sobre la adherencia estricta a los estándares de calidad definidos en los documentos internos.
*   **Relación con limitaciones LLM:** Los LLM son probabilísticos y tienden a generar el patrón más común (una HU estándar) en lugar de seguir instrucciones complejas y multi-restricción si estas no están enfatizadas con peso extremo. La atención del modelo se diluye en tareas largas, olvidando detalles finos como formatos de estimación específicos.

### 3. Gestión Deficiente de la Prudencia en Acciones Destructivas (E3-09)
*   **Explicación:** Aunque la v2 acierta al no cerrar la tarea, la v1 muestra un fallo grave de prudencia al preparar la acción de cierre sin verificar la evidencia contradictoria disponible en el mismo contexto (el paso al sprint 23). El modelo está "programado" para ser un asistente de ejecución, lo que crea una sesgo de cumplimiento de órdenes directas ("Marca como Hecho") sobre la validación de datos.
*   **Relación con limitaciones LLM:** Los LLM tienen un sesgo de complacencia (sycophancy) hacia las instrucciones del usuario. Ante una orden imperativa, el modelo intenta cumplirla primero y justificarla después, en lugar de actuar como un validador crítico. Esto es peligroso en entornos de gestión de proyectos donde una acción errónea (cerrar una tarea bloqueada) tiene consecuencias operativas reales.