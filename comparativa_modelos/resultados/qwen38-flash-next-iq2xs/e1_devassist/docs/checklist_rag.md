# docs/checklist_rag.md

| Criterio | Valor | Umbral | ¿Cumple? |
| :--- | :--- | :--- | :--- |
| Recuperación | 92.9 % | ≥ 85 % | Sí |
| Cita correcta | 92.9 % | ≥ 80 % | Sí |
| Abstención correcta | 100.0 % | 100 % | Sí |
| Respuesta correcta | 57.1 % | ≥ 80 % | No |

### Justificación de umbrales
Los umbrales se establecen según los criterios de calidad definidos en el curso para garantizar la fiabilidad del sistema RAG:
*   **Recuperación ≥ 85 %**: Asegura que la mayoría de las fuentes relevantes se localicen en el contexto.
*   **Cita correcta ≥ 80 %**: Garantiza la trazabilidad y verificabilidad de la información proporcionada.
*   **Abstención correcta 100 %**: Obliga al sistema a no alucinar cuando la información no está disponible.
*   **Respuesta correcta ≥ 80 %**: Mide la utilidad final y la precisión semántica de la respuesta generada.

### Análisis de incumplimiento: Respuesta correcta (57.1 %)

**Causa raíz:**
El bajo porcentaje de respuestas correctas, a pesar de una alta recuperación y cita correcta, indica un problema de **síntesis y extracción de detalles específicos** por parte del modelo LLM, no de búsqueda.

1.  **Formato de salida incorrecto**: En preguntas como *"¿Qué longitud de línea se usa con black?"* o *"¿Qué prefijos de commit se usan?"*, el sistema recupera la fuente correcta pero responde con marcadores de referencia (`[1]`) en lugar de extraer el dato concreto ("100 caracteres", "feat, fix...").
2.  **Pérdida de contexto en respuestas parciales**: En la pregunta sobre el token expuesto, la respuesta es correcta pero incompleta respecto a la norma esperada (falta la mención al gestor de secretos), lo que se penaliza como incorrecta.
3.  **Fallo en recuperación de datos específicos**: La pregunta sobre las reglas de `ruff` (ATL-DES-004) no se recuperó (`fuente_recuperada: false`), lo que provocó una abstención correcta pero una respuesta incorrecta por falta de información en el índice.

**Acción prevista:**
1.  **Ajuste del Prompt de Síntesis**: Modificar el prompt del LLM para exigir explícitamente que la respuesta contenga el dato concreto extraído del texto recuperado, prohibiendo el uso exclusivo de referencias numéricas como respuesta final.
2.  **Revisión del Chunking/Índice**: Investigar por qué la norma ATL-DES-004 no se recuperó. Posiblemente el fragmento está demasiado aislado o la query no coincide semánticamente. Se recomienda mejorar la indexación de normas específicas o añadir sinónimos/keywords al índice.
3.  **Refinamiento de la extracción**: Asegurar que el modelo capture todos los componentes de la norma esperada (ej. revocar + gestor de secretos) mediante instrucciones más detalladas en el prompt de respuesta.