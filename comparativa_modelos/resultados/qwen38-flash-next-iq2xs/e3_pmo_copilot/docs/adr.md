# ADR-001: Estrategia de troceado de documentos

**Estado:** Aceptado
**Fecha:** 2026-12-15
**Decisores:** Equipo R3 · PMO Copilot

## Contexto
El sistema debe recuperar información de actas de reunión, metodologías y backlogs para generar informes y acciones. Los datos de prueba indican que el troceado por secciones genera 76 fragmentos (máx. 1.000 caracteres) y el troceado por caracteres genera 44 fragmentos (800 caracteres con solape de 100). El troceado por caracteres ha demostrado cortar tablas y apartados por la mitad, lo que degrada la calidad de la respuesta.

## Opciones consideradas

| Opción | A favor | En contra | Evidencia |
| --- | --- | --- | --- |
| **Troceado por secciones** | Mantiene la coherencia semántica de apartados como "Acciones" o "Riesgos". Evita cortar tablas. | Puede generar fragmentos muy largos si una sección es extensa, aunque el límite de 1.000 caracteres lo controla. | Los datos de prueba muestran que este método recupera correctamente las acciones del acta del 24/11 (E3-02) y los riesgos del informe (E3-04). |
| **Troceado por caracteres (800 + solape 100)** | Uniformidad en el tamaño de los fragmentos. | Corta tablas y apartados por la mitad, rompiendo el contexto necesario para extraer responsables, fechas o valores de exposición. | Los datos de prueba indican explícitamente que este método "corta tablas y apartados por la mitad". |

## Decisión
Se adopta el **troceado por secciones** con un límite máximo de 1.000 caracteres por fragmento.

## Consecuencias
*   **Positivas:** Mayor precisión en la recuperación de datos estructurados (tablas de acciones, riesgos y semáforos). Mejor alineación con la estructura de los documentos fuente (actas, metodología).
*   **Negativas:** Posible aumento en el número de tokens de contexto si una sección es muy densa, aunque el límite de 1.000 caracteres mitiga esto.
*   **Revisión:** Se revisará si el volumen de documentos supera los 12 actuales y el número de trozos por sección se vuelve excesivo para el contexto del modelo, o si aparecen documentos sin una estructura de secciones clara.

---

# ADR-002: Distribución de fuentes (RAG vs. Contexto Fijo vs. Herramienta)

**Estado:** Aceptado
**Fecha:** 2026-12-15
**Decisores:** Equipo R3 · PMO Copilot

## Contexto
El asistente debe manejar tres tipos de información: reglas metodológicas estáticas, datos transaccionales del proyecto (backlog, actas) y cálculos o actualizaciones de estado. Es necesario definir qué información se inyecta siempre, cuál se recupera dinámicamente y cuál se gestiona mediante herramientas.

## Opciones consideradas

| Opción | A favor | En contra | Evidencia |
| --- | --- | --- | --- |
| **Todo en RAG** | Simplicidad de arquitectura. | Ineficiente para reglas fijas (metodología). Riesgo de alucinación si el RAG no recupera la norma exacta. | La metodología (ATL-PMO-009) es estable y debe aplicarse siempre. |
| **Metodología en Contexto Fijo, Datos en RAG, Backlog en Herramienta** | Garantiza el cumplimiento de la norma (DoR, DoD, semáforos). El RAG recupera el contexto específico de la reunión. La herramienta permite leer/escribir el backlog con confirmación humana. | Mayor complejidad de integración. | El encargo especifica que el backlog se mantiene "con confirmación humana para los cambios", lo que sugiere una herramienta de escritura/lectura estructurada. La metodología es el marco de trabajo constante. |

## Decisión
1.  **Contexto Fijo:** La metodología de gestión de proyectos (`09_metodologia_proyectos.md`). Se inyecta siempre para garantizar el cumplimiento de formatos (historias, semáforos, riesgos).
2.  **RAG (Retrieval-Augmented Generation):** Actas de reunión (`2026-11-*.md`) e informes de estado previos. Se recuperan según la consulta para extraer decisiones, acciones y riesgos específicos.
3.  **Herramienta (Tool):** El backlog (`backlog.json`). Se accede mediante una herramienta de lectura/escritura para consultar estados y proponer cambios, requiriendo confirmación humana antes de persistir.

## Consecuencias
*   **Positivas:** Cumplimiento normativo garantizado. Precisión en datos transaccionales. Control humano sobre los cambios en el backlog.
*   **Negativas:** Dependencia de la calidad de la indexación para el RAG. Necesidad de desarrollar la interfaz de herramienta para el backlog.
*   **Revisión:** Si la metodología cambia frecuentemente, se moverá a RAG. Si el backlog se vuelve demasiado grande para una herramienta simple, se evaluará una base de datos vectorial específica para él.

---

# ADR-003: Política de abstención y permisos de documentos

**Estado:** Aceptado
**Fecha:** 2026-12-15
**Decisores:** Equipo R3 · PMO Copilot

## Contexto
El sistema debe operar con precisión y sin inventar datos. Los documentos tienen clasificaciones (ej. "Interno") y el encargo prohíbe inventar cifras o normas. Es necesario definir cuándo el sistema debe abstenerse de responder y qué documentos son accesibles.

## Opciones consideradas

| Opción | A favor | En contra | Evidencia |
| --- | --- | --- | --- |
| **Respuesta siempre (con alucinación controlada)** | Mayor utilidad percibida. | Alto riesgo de inventar cifras o normas no existentes. Viola el principio de "sin relleno" y "no inventes cifras". | El encargo prohíbe explícitamente inventar datos. |
| **Abstención estricta si no hay evidencia en el contexto recuperado** | Garantiza la veracidad. Solo responde con datos de los documentos facilitados. | Puede parecer menos útil si la información no está indexada correctamente. | El encargo indica: "Usa solo datos del material facilitado: no inventes cifras, mediciones ni normas". |

## Decisión
Se aplica una **política de abstención estricta**.
1.  **Permisos:** Solo se accede a documentos clasificados como "Interno" o públicos del proyecto. No se inventan fuentes externas.
2.  **Abstención:** Si la información solicitada no se encuentra en el contexto recuperado (RAG) o en el contexto fijo (Metodología), el sistema debe responder indicando que no dispone de esa información en los documentos facilitados, en lugar de generar una respuesta especulativa.
3.  **Cálculos:** Los cálculos (ej. exposición de riesgos, desviación de semáforos) solo se realizan si los valores base (probabilidad, impacto, desviación %) están explícitos en los documentos.

## Consecuencias
*   **Positivas:** Máxima fiabilidad y cumplimiento de la restricción de no inventar datos. Alineación con la necesidad de precisión del PMO.
*   **Negativas:** Posibles respuestas negativas si la recuperación (RAG) falla o si la información no está en los documentos.
*   **Revisión:** Se revisará si la tasa de abstenciones es demasiado alta debido a fallos de recuperación, lo que podría indicar la necesidad de mejorar el troceado o la indexación, no de cambiar la política de abstención.