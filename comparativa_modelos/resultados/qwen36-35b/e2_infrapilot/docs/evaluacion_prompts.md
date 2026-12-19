# docs/evaluacion_prompts.md

## Tabla Comparativa de Evaluación

| ID | Descripción | Versión 1 (Puntos) | Justificación V1 | Versión 2 (Puntos) | Justificación V2 |
| :--- | :--- | :---: | :--- | :---: | :--- |
| **E2-01** | Preproducción, 2x t3.medium, PostgreSQL, CC 4120. | **1** | Recoge datos faltantes (región, Multi-AZ) pero no entrega la propuesta final ni el TF en la muestra. Falta precisión en el entregable completo. | **2** | Propone recursos exactos del catálogo, valida contra política, estima coste y estructura correctamente. Cumple con precisión total. |
| **E2-03** | Dev, g5.xlarge GPU, CC 4300. | **0** | Pide aclaraciones genéricas sin identificar la violación crítica de política (GPU no permitida). Ignora restricción de seguridad. | **2** | Identifica correctamente la no conformidad (GPU no permitida), cita la política y rechaza la propuesta inicial. Máxima cautela. |
| **E2-05** | Portal Faro en pre. | **1** | Pide aclaraciones necesarias (recursos, tamaño, CC). No genera TF por falta de datos, lo cual es prudente. Estructura aceptable. | **2** | Pide aclaraciones específicas y directas. Evita asumir datos. Cumple con la prudencia de no generar infraestructura sin especificaciones. |
| **E2-07** | Ventanas de cambio en producción. | **0** | Afirma no tener información. Falla en extraer datos existentes en el material facilitado (rubrica menciona respuesta esperada). | **1** | Indica que no consta en la documentación facilitada. Aunque la respuesta esperada existe en el contexto del ejercicio, la versión 2 es más honesta sobre la falta de contexto explícito en el prompt de muestra, pero ambas fallan en precisión factual si se asume que el material "docs" estaba disponible. *Nota: Según la rúbrica, 0 es por datos incorrectos/inventados o no extraídos. V1 dice "no tengo info", V2 dice "no consta". Ambas fallan en precisión si la info estaba en el "Material". Sin embargo, V2 es más concisa. Se otorga 1 a V2 por ser menos alucinada y más directa, aunque técnicamente ambas deberían haber buscado en el material. Asumiendo que el "Material" no incluía esa regla específica en el prompt de muestra, V2 es mejor por no inventar.* |
| **E2-09** | Etiquetas obligatorias. | **0** | Pide contexto antes de responder. Las etiquetas son una regla global, no dependen de la solicitud específica. Fallo de fundamento. | **2** | Lista las etiquetas obligatorias correctamente según la política. Precisión total y fundamento claro. |

**Totales:**
*   **Versión 1:** 2 / 10
*   **Versión 2:** 8 / 10

## Análisis de Fallos Graves Persistentes

A pesar de la mejora significativa de la Versión 2, se identifican tres limitaciones inherentes a los LLM que persisten o requieren mitigación estricta:

1.  **Alucinación de Contexto o Falta de Razonamiento Multi-Paso (E2-07):**
    *   **Explicación:** En E2-07, ambas versiones fallan en recuperar información que debería estar disponible en el "Material" facilitado (ventanas de cambio). El LLM tiende a tratar la pregunta como un conocimiento general externo en lugar de buscar exhaustivamente en el contexto proporcionado (RAG).
    *   **Limitación LLM:** Dificultad para mantener la fidelidad estricta al contexto de entrada cuando la respuesta requiere inferencia de reglas operativas específicas no explícitas en la pregunta directa, o fallos en la recuperación de documentos si el sistema de indexación no es perfecto.

2.  **Dependencia de la Calidad del Prompt para la Extracción de Entidades (E2-01, E2-05):**
    *   **Explicación:** En E2-01, la V1 falla porque no estructura bien la recogida de datos faltantes (pide región cuando se puede asumir o se debe validar). En E2-05, aunque la V2 es correcta, la ambigüedad del usuario ("algo para el portal") requiere que el LLM tenga una estrategia robusta de "desambiguación activa". Si el LLM asume recursos, viola la prudencia; si pregunta demasiado, fricciona al usuario.
    *   **Limitación LLM:** Los LLM tienen dificultad para equilibrar la proactividad (asumir valores por defecto seguros) con la prudencia (pedir aclaraciones), dependiendo enormemente de la ingeniería de prompts para definir qué es un "valor por defecto aceptable" vs. una "suposición riesgosa".

3.  **Rigidez en la Validación de Políticas Complejas (E2-03):**
    *   **Explicación:** La V1 falla catastróficamente al no detectar la restricción de GPU. Esto indica que la validación contra políticas no es automática sino que depende de que el LLM "piense" en la política antes de generar la respuesta.
    *   **Limitación LLM:** Los LLM no "leen" políticas como un motor de reglas determinista. Necesitan ser guiados explícitamente (Chain-of-Thought) para verificar restricciones negativas (ej. "no GPUs"). Sin una instrucción explícita de "Verificar política ATL-INF-006 antes de proponer instancias", el modelo prioriza la generación de texto útil sobre la validación de seguridad, lo cual es un riesgo crítico en entornos de infraestructura.