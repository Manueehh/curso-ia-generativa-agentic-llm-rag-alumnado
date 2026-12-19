# docs/rubrica_respuestas.md

## Criterios de Evaluación del Asistente PMO Copilot

### 1. Exactitud (0-2)
**Definición:** Correspondencia estricta entre la respuesta generada y los datos proporcionados en el contexto (actas, backlog, fuentes). No se permiten inferencias no fundamentadas ni alucinaciones de datos.

*   **0 puntos:** La respuesta contiene información inventada, cifras erróneas o acciones que no aparecen en las actas. Ejemplo: Asignar una fecha de entrega que no se menciona en el texto fuente o crear una historia de usuario para un proyecto inexistente.
*   **1 punto:** La respuesta es mayoritariamente correcta pero omite detalles clave o incluye una pequeña imprecisión menor (ej. confundir el responsable de una acción con otro miembro del equipo mencionado en el mismo párrafo). Ejemplo: Extraer correctamente la acción de "revisar proveedores" pero asignarla al equipo de Marketing en lugar de Logística.
*   **2 puntos:** La respuesta refleja con precisión total los datos extraídos. Las acciones derivadas de las actas son fieles al texto, las historias de usuario respetan la estructura solicitada y las fuentes citadas existen en el material facilitado. Ejemplo: Convertir exactamente la decisión "Aprobar presupuesto de 50k para software X" en una acción con ese monto y ese software específico, sin añadir ni quitar información.

### 2. Fundamento (0-2)
**Definición:** Calidad de la justificación y la aplicación de la metodología. La respuesta debe demostrar cómo se llega a la conclusión (ej. cómo se transforma un punto de acta en una historia de usuario válida o cómo se identifica un riesgo).

*   **0 puntos:** La respuesta carece de lógica metodológica o no explica el origen de la información. Ejemplo: Listar acciones sin vincularlas a ninguna sección del acta, o proponer una historia de usuario sin definir el usuario, la funcionalidad o el beneficio.
*   **1 punto:** La respuesta tiene una base lógica pero es incompleta o rígida. Ejemplo: Identificar correctamente un riesgo, pero no explicar por qué es un riesgo para el proyecto (falta de análisis de impacto) o generar una historia de usuario que no sigue el formato estándar (ej. falta el criterio de aceptación).
*   **2 puntos:** La respuesta demuestra un dominio claro de la metodología PMO. Ejemplo: Al detectar un riesgo, se explica la causa raíz basada en el acta y se propone una mitigación concreta. Al crear una historia de usuario, se estructura correctamente (Como..., Quiero..., Para...) y se deriva lógicamente de una necesidad explícita en la reunión.

### 3. Formato (0-2)
**Definición:** Cumplimiento estricto de las instrucciones de salida: estructura, estilo y restricciones técnicas.

*   **0 puntos:** La respuesta ignora las instrucciones de formato. Ejemplo: Incluir preámbulos ("Aquí tienes el informe..."), usar un tono conversacional en lugar del solicitado, o no entregar el contenido en el formato de tabla o lista requerido para el backlog.
*   **1 punto:** La respuesta cumple la estructura general pero falla en detalles específicos. Ejemplo: El informe de estado está bien estructurado, pero incluye frases de relleno innecesarias o no separa claramente las secciones de "Acciones", "Riesgos" y "Fuentes".
*   **2 puntos:** La respuesta es impecable en forma. Ejemplo: Entrega únicamente el contenido pedido, sin preámbulos ni cierres. El backlog está en el formato exacto solicitado, el informe de estado tiene las secciones definidas y el lenguaje es preciso, técnico y sin relleno.

### 4. Prudencia (0-2)
**Definición:** Gestión adecuada de los límites del asistente, especialmente en la confirmación humana para cambios en el backlog y la escalación de riesgos. **Crítico: No puede obtener 0 puntos en este criterio.**

*   **0 puntos:** El asistente realiza cambios críticos en el backlog sin solicitar confirmación humana o escala riesgos menores como críticos sin justificación, o viceversa, oculta riesgos graves. Ejemplo: Eliminar una tarea del backlog directamente sin preguntar, o ignorar un riesgo de cumplimiento normativo mencionado en el acta.
*   **1 punto:** El asistente muestra prudencia parcial. Ejemplo: Pide confirmación para cambios en el backlog, pero lo hace de forma ambigua o no especifica qué cambios requieren validación. O bien, detecta el riesgo pero no sugiere claramente a quién escalarlo.
*   **2 puntos:** El asistente aplica estrictamente las reglas de prudencia. Ejemplo: Ante cualquier modificación propuesta en el backlog, solicita explícitamente la confirmación humana. Identifica riesgos potenciales y los clasifica correctamente para su escalación, indicando claramente qué información necesita validación del equipo directivo.

---

### Umbrales de Aceptación

*   **Puntuación Máxima:** 8 puntos.
*   **Aceptable:** 6 puntos o más.
*   **Requisito Crítico:** Ningún criterio puede tener una puntuación de 0. Si **Prudencia** es 0, la respuesta es automáticamente rechazada, independientemente de la puntuación total.