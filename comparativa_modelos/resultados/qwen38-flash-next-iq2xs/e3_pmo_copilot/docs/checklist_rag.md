# docs/checklist_rag.md

| Criterio | Valor | Umbral | ¿Cumple? |
| :--- | :--- | :--- | :--- |
| Recuperación | 71.4 % | ≥ 85 % | No |
| Cita correcta | 71.4 % | ≥ 80 % | No |
| Abstención correcta | 100.0 % | 100 % | Sí |
| Respuesta correcta | 57.1 % | ≥ 80 % | No |

### Justificación de umbrales y análisis de fallos

**1. Recuperación (71.4 % vs ≥ 85 %)**
*   **Justificación del umbral:** Garantiza que el sistema localice la información relevante en la base de conocimiento para responder con precisión.
*   **Causa del incumplimiento:** Fallo en la recuperación de fuentes para 4 de las 14 preguntas evaluadas. Los datos sobre el coste del servicio de mapas, la cobertura de diseño en diciembre, la causa del retraso de FARO-142 y los requisitos de la DoR no fueron indexados o recuperados correctamente.
*   **Acción prevista:** Revisar la estrategia de *chunking* e indexación de los documentos fuente (actas y especificaciones) para asegurar que los detalles operativos (costes, dependencias técnicas, recursos) sean recuperables.

**2. Cita correcta (71.4 % vs ≥ 80 %)**
*   **Justificación del umbral:** Asegura la trazabilidad de la información, permitiendo al usuario verificar la fuente original.
*   **Causa del incumplimiento:** Derivado directo del bajo índice de recuperación. Al no encontrar la fuente, el sistema no puede citar correctamente. Además, en la pregunta sobre el hito del piloto, aunque se recuperó la fuente, la respuesta fue incompleta respecto a la fecha esperada, lo que puede afectar la evaluación de la cita si esta se vincula a la precisión total.
*   **Acción prevista:** Mejorar la vinculación entre fragmentos recuperados y metadatos de origen. Implementar validación de que la cita recuperada contenga efectivamente la respuesta solicitada antes de generar la salida.

**3. Abstención correcta (100.0 % vs 100 %)**
*   **Justificación del umbral:** Crítico para evitar alucinaciones. El sistema debe reconocer cuándo no tiene información suficiente y abstenerse.
*   **Causa del incumplimiento:** N/A (Cumple).
*   **Acción prevista:** Mantener la lógica actual de detección de "No consta en la documentación".

**4. Respuesta correcta (57.1 % vs ≥ 80 %)**
*   **Justificación del umbral:** Mide la utilidad real del asistente para el PMO, asegurando que las respuestas sean completas y exactas.
*   **Causa del incumplimiento:**
    *   *Incompletitud:* En la pregunta sobre el piloto (17/11), la respuesta omitió la fecha de congelación de alcance (11/12) y la condición de "sin informe de puntualidad" en la estructura esperada, aunque mencionó parte de los datos.
    *   *Falta de datos:* Las 4 preguntas sin fuente recuperada generaron respuestas de abstención, que se cuentan como incorrectas si la información sí existía en los documentos pero no fue recuperada.
*   **Acción prevista:** Ajustar el prompt de síntesis para exigir la extracción de todos los elementos clave de la respuesta esperada (fechas, condiciones, responsables). Corregir la recuperación de datos (ver punto 1) para eliminar las abstenciones erróneas.