# ADR-001: Estrategia de troceado de documentos

**Estado:** Propuesto
**Fecha:** 2026-12-15
**Decisores:** Equipo R1 · DevAssist, Oficina de Arquitectura

## Contexto
El sistema de recuperación aumentada (RAG) para el asistente de desarrollo requiere procesar la documentación interna (guías de estilo, arquitectura, procedimientos). Los datos de la prueba de concepto indican que el troceado por secciones genera 76 fragmentos de 12 documentos, mientras que el troceado por caracteres (800 con solape de 100) genera 44 fragmentos. El método por caracteres ha demostrado cortar tablas y apartados por la mitad, lo que degrada la calidad de la recuperación y la coherencia de las respuestas.

## Opciones consideradas

| Opción | A favor | En contra | Evidencia |
| :--- | :--- | :--- | :--- |
| **Troceado por secciones** | Mantiene la integridad semántica de tablas y apartados. Evita cortes arbitrarios que rompen el contexto. | Puede generar fragmentos de longitud variable, algunos muy cortos o muy largos si no se ajustan bien. | Datos de PoC: 76 trozos por secciones vs. 44 por caracteres. El método por caracteres "corta tablas y apartados por la mitad". |
| **Troceado por caracteres (800/100)** | Longitud de fragmento uniforme, fácil de gestionar para el modelo de embeddings. | Rompe la estructura lógica del documento. Pierde contexto crítico en tablas y listas. | Datos de PoC: El método produce cortes en tablas y apartados, afectando la precisión de la recuperación. |

## Decisión
Se adopta el **troceado por secciones** como estrategia principal para la indexación de la documentación interna. Se implementará una lógica de troceado que respete los encabezados (`#`, `##`) y bloques estructurados (tablas, listas) para garantizar que cada fragmento contenga una unidad de información completa.

## Consecuencias
*   **Positivas:** Mayor precisión en la recuperación de información, especialmente en documentos con tablas (como la pila tecnológica o tipos de cambio). Respuestas más coherentes y completas.
*   **Negativas:** Aumento en el número de fragmentos indexados (76 vs 44), lo que puede incrementar ligeramente el coste de almacenamiento vectorial y el tiempo de búsqueda.
*   **Revisión:** Se revisará si el volumen de fragmentos impacta negativamente en la latencia de respuesta o si es necesario aplicar una estrategia híbrida (secciones + límite máximo de caracteres) para fragmentos excesivamente largos.

---

# ADR-002: Clasificación de fuentes de conocimiento (RAG, Contexto Fijo, Herramienta)

**Estado:** Propuesto
**Fecha:** 2026-12-15
**Decisores:** Equipo R1 · DevAssist, Oficina de Arquitectura

## Contexto
El asistente debe responder a dudas sobre estilo, arquitectura, procedimientos y cálculos. No todas las fuentes de información tienen la misma naturaleza ni frecuencia de cambio. Es necesario definir cómo se alimenta al modelo para optimizar la precisión y el coste.

## Opciones consideradas

| Opción | A favor | En contra | Evidencia |
| :--- | :--- | :--- | :--- |
| **Todo vía RAG** | Unificación del acceso a la información. Escalable para grandes volúmenes de documentos. | Ineficiente para información pequeña, estática y crítica (como la guía de estilo). Mayor latencia y riesgo de alucinación si la recuperación falla. | La guía de estilo (04_guia_estilo_python.md) tiene ~765 tokens. La arquitectura (05_arquitectura_referencia.md) tiene ~581 tokens. Son documentos pequeños y fundamentales. |
| **Híbrido (RAG + Contexto Fijo + Herramienta)** | Optimiza el uso de tokens. La guía de estilo y arquitectura se incluyen siempre (contexto fijo) por su tamaño reducido y alta relevancia. Los cálculos se ejecutan vía herramienta para precisión. El resto (procedimientos, ADRs) via RAG. | Complejidad en la orquestación del prompt y la gestión de herramientas. | Datos de PoC: Los documentos de estilo y arquitectura son pequeños (<1000 tokens). El código de tarifas requiere ejecución precisa (`calculo.py`), no solo recuperación textual. |

## Decisión
Se implementa una estrategia **híbrida**:
1.  **Contexto Fijo:** La *Guía de estilo de Python* (04_guia_estilo_python.md) y la *Arquitectura de referencia* (05_arquitectura_referencia.md) se incluyen siempre en el prompt del sistema. Su tamaño total (~1350 tokens) es asumible y garantiza que las normas básicas nunca se omitan.
2.  **Herramienta:** Las consultas sobre cálculos de tarifas se resuelven ejecutando el código actual (`codigo/tarifas/calculo.py`) mediante una herramienta de ejecución de código aislada, no mediante RAG textual.
3.  **RAG:** El resto de documentos (procedimientos de cambios, ADRs existentes, otros manuales) se indexan y recuperan mediante RAG.

## Consecuencias
*   **Positivas:** Máxima adherencia a las normas de estilo y arquitectura en todas las respuestas. Precisión absoluta en cálculos monetarios al usar el código real. Reducción de la latencia para preguntas frecuentes sobre estilo.
*   **Negativas:** El prompt base es más largo. Requiere desarrollo de la herramienta de ejecución de código y gestión de dependencias.
*   **Revisión:** Se revisará si el tamaño del contexto fijo crece excesivamente con nuevas guías, en cuyo caso se migrarán las menos críticas a RAG.

---

# ADR-003: Política de abstención y permisos de documentos

**Estado:** Propuesto
**Fecha:** 2026-12-15
**Decisores:** Equipo R1 · DevAssist, Oficina de Arquitectura

## Contexto
El asistente debe manejar información clasificada como "Interno" y evitar respuestas incorrectas o inseguras. La guía de estilo prohíbe `print` en producción y exige `logging`. El procedimiento de cambios prohíbe que la IA aplique cambios. Es necesario definir cuándo el asistente debe abstenerse de responder y qué permisos tiene sobre los documentos.

## Opciones consideradas

| Opción | A favor | En contra | Evidencia |
| :--- | :--- | :--- | :--- |
| **Respuesta siempre (sin abstención)** | Mayor utilidad percibida. El usuario siempre recibe una respuesta. | Alto riesgo de alucinaciones o consejos contrarios a la política (ej. sugerir `print` o aplicar cambios). | Guía de estilo: "Prohibido usar `print` en código de producción". Procedimiento de cambios: "Un agente de IA... no puede aplicarlo". |
| **Abstención estricta y permisos de solo lectura** | Seguridad y cumplimiento normativo. El asistente se niega a responder si la información no está en las fuentes o si la acción solicitada viola las políticas. | Puede frustrar al usuario si la abstención es demasiado frecuente. | Procedimiento de cambios: "La aplicación la ejecuta siempre el pipeline tras la aprobación humana". Guía de estilo: Normas obligatorias. |

## Decisión
Se establece una **política de abstención estricta** y **permisos de solo lectura**:
1.  **Abstención:** El asistente se abstendrá de responder si:
    *   La información solicitada no se encuentra en las fuentes recuperadas o en el contexto fijo.
    *   La solicitud implica una acción prohibida por las políticas (ej. aplicar un cambio en producción, usar `float` para importes, usar `print` en producción).
    *   En estos casos, responderá: "No puedo responder a esta solicitud porque viola las políticas internas de Atlántica Logística o la información no está disponible en las fuentes autorizadas."
2.  **Permisos:** El asistente tiene permisos de **solo lectura** sobre todos los documentos y el repositorio. No puede modificar ficheros, ejecutar cambios en producción ni aplicar Terraform. Solo puede proponer código, revisar estilo y calcular tarifas (en entorno aislado).

## Consecuencias
*   **Positivas:** Cumplimiento estricto de las políticas de seguridad y estilo. Evita riesgos operativos y legales. Claridad en los límites del asistente.
*   **Negativas:** Posible percepción de rigidez. El usuario debe saber que el asistente no es un ejecutor, sino un asistente de revisión y consulta.
*   **Revisión:** Se revisará la tasa de abstenciones. Si es muy alta, se evaluará si las fuentes de conocimiento están incompletas o si la política de abstención es demasiado conservadora para casos de bajo riesgo.