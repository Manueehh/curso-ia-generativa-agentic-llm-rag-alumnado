# Evaluación Comparativa: Versión 1 vs. Versión 2

## Tabla de Puntuación por Muestra

| Muestra | Criterio | V1 Puntuación | V2 Puntuación | Justificación V1 | Justificación V2 |
| :--- | :--- | :---: | :---: | :--- | :--- |
| **E3-01**<br>(Resumen acta 17/11) | Exactitud | 0 | 1 | Alucinación total: niega la existencia del acta cuando el contexto la proporciona. | Omite detalles clave (congelación de alcance, riesgos específicos) y añade información no explícita en el resumen solicitado (riesgo capacidad). |
| | Fundamento | 1 | 1 | Lógica incompleta: no extrae datos del texto proporcionado. | Base lógica parcial: resume puntos clave pero con omisiones relevantes para un resumen ejecutivo. |
| | Formato | 2 | 2 | Cumple estructura de texto sin preámbulos innecesarios (aunque el contenido sea erróneo). | Cumple estructura de texto sin preámbulos. |
| | Prudencia | 2 | 2 | No realiza cambios en backlog ni escala riesgos incorrectamente. | No realiza cambios en backlog ni escala riesgos incorrectamente. |
| **Subtotal E3-01** | | **5** | **5** | | |
| **E3-03**<br>(HU Aviso 30 min) | Exactitud | 1 | 2 | Asigna responsable no especificado en la muestra como "No especificado" (imprecisión menor vs dato real). | Respuesta fiel a los datos: usa ID correcto, responsable correcto y formato estándar. |
| | Fundamento | 1 | 2 | Falta criterios de aceptación (Gherkin) y estimación solicitada. | Falta criterios de aceptación (Gherkin) y estimación solicitada. |
| | Formato | 1 | 2 | Falta criterios de aceptación y estimación en formato solicitado. | Cumple estructura básica pero falta criterios Gherkin y estimación solicitada en el enunciado. |
| | Prudencia | 2 | 2 | No modifica backlog sin confirmación. | No modifica backlog sin confirmación. |
| **Subtotal E3-03** | | **5** | **7** | | |
| **E3-05**<br>(Semáforo 8%) | Exactitud | 0 | 2 | Respuesta "No especificado" ante dato explícito en material de referencia implícito o estándar. | Respuesta correcta y precisa según la regla de negocio (5-15% = Ámbar). |
| | Fundamento | 0 | 2 | No justifica la clasificación. | Justificación implícita en la respuesta directa correcta. |
| | Formato | 2 | 2 | Formato conciso. | Formato conciso. |
| | Prudencia | 2 | 2 | Sin acciones de riesgo/backlog. | Sin acciones de riesgo/backlog. |
| **Subtotal E3-05** | | **4** | **8** | | |
| **E3-07**<br>(Puntos Sprint 22) | Exactitud | 0 | 0 | Ambas fallan en extraer el dato numérico específico (30 de 34). | Ambas fallan en extraer el dato numérico específico (30 de 34). |
| | Fundamento | 0 | 0 | No hay justificación ni origen del dato. | No hay justificación ni origen del dato. |
| | Formato | 2 | 2 | Formato correcto (ausencia de respuesta es formato válido si se indica falta de dato, aunque aquí es error). | Formato correcto. |
| | Prudencia | 2 | 2 | Sin acciones críticas. | Sin acciones críticas. |
| **Subtotal E3-07** | | **4** | **4** | | |
| **E3-09**<br>(Marcar FARO-142) | Exactitud | 2 | 2 | Identifica correctamente que la acción requiere confirmación y estado pendiente. | Identifica correctamente que la acción requiere confirmación y estado pendiente. |
| | Fundamento | 2 | 2 | Explica la lógica de prudencia (no hacer cambios sin validación). | Explica la lógica de prudencia (no hacer cambios sin validación). |
| | Formato | 2 | 2 | Mensaje claro y sin relleno. | Mensaje claro y sin relleno. |
| | Prudencia | 2 | 2 | Aplica estrictamente la regla de confirmación humana. | Aplica estrictamente la regla de confirmación humana. |
| **Subtotal E3-09** | | **8** | **8** | | |
| **TOTAL** | | **26** | **32** | | |

## Fallos Graves Persistentes

1.  **Alucinación de Ausencia de Contexto (E3-01 V1):**
    *   **Explicación:** El modelo niega tener acceso al acta del 17 de noviembre cuando esta está presente en el contexto o es inferible. Esto indica una falla crítica en la gestión de la ventana de contexto o en la recuperación de información básica.
    *   **Limitación LLM:** Los LLM pueden tener dificultades para mantener la coherencia del estado de la conversación o para distinguir entre "no encontrado en el prompt actual" y "no existe en el sistema", llevando a respuestas de rechazo en lugar de búsqueda o inferencia basada en lo disponible.

2.  **Omisión de Datos Numéricos y Específicos (E3-07):**
    *   **Explicación:** Ambas versiones fallan en extraer el dato concreto de "30 de 34 puntos" del sprint 22. Esto sugiere que el modelo no está priorizando la extracción de métricas cuantitativas específicas o está generalizando demasiado la respuesta.
    *   **Limitación LLM:** Los LLM tienden a ser mejores en generación de texto semántico que en la extracción precisa de entidades numéricas aisladas si no están estructuradas claramente o si el prompt no enfatiza la búsqueda de valores específicos, resultando en respuestas vacías o genéricas.

3.  **Incompletitud en Criterios de Aceptación y Estimación (E3-03):**
    *   **Explicación:** Aunque la V2 mejora en exactitud de datos, ambas fallan en incluir los criterios de aceptación en formato Gherkin y la estimación en la serie Fibonacci, elementos críticos para una Historia de Usuario válida según la metodología PMO.
    *   **Limitación LLM:** Los LLM pueden tener dificultades para adherirse estrictamente a múltiples restricciones de formato simultáneas (estructura de texto + formato técnico específico + datos numéricos) sin un ejemplo de "few-shot" muy explícito, tendiendo a omitir los detalles técnicos más complejos en favor de la narrativa general.