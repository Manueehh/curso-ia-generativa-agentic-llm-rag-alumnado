**ADR-001: Estrategia de troceado de documentos**

*   **Estado:** Aprobado
*   **Fecha:** 2026-12-15
*   **Decisores:** Equipo R3 · PMO Copilot
*   **Contexto:** El sistema requiere procesar 12 documentos para el asistente de la PMO. Se han evaluado dos métodos de troceado.
*   **Opciones consideradas:**

| Opción | A favor | En contra | Evidencia |
| --- | --- | --- | --- |
| Troceado por secciones (máx. 1.000 caracteres) | Mantiene la coherencia temática de los apartados. | Genera 76 trozos; puede fragmentar tablas y secciones largas. | Datos de troceado actuales. |
| Troceado por caracteres (800 con solape de 100) | Reduce el número de trozos a 44. | Corta tablas y apartados por la mitad, perdiendo contexto. | Datos de troceado actuales. |

*   **Decisión:** Se adopta el troceado por secciones.
*   **Consecuencias:**
    *   **Positivas:** Mayor precisión en la recuperación de información contextual.
    *   **Negativas:** Mayor volumen de trozos (76) y posible fragmentación de tablas.
    *   **Revisión:** Si la precisión en la recuperación de tablas disminuye, se evaluará un troceado híbrido.

**ADR-002: Clasificación de fuentes para RAG, contexto fijo y herramientas**

*   **Estado:** Aprobado
*   **Fecha:** 2026-12-15
*   **Decisores:** Equipo R3 · PMO Copilot
*   **Contexto:** Definir cómo se alimentará el asistente para cumplir con las tareas de conversión de actas, gestión de backlog y reportes.
*   **Opciones consideradas:**

| Opción | A favor | En contra | Evidencia |
| --- | --- | --- | --- |
| Todo en RAG | Facilita la escalabilidad de documentos. | Puede introducir ruido en las reglas de metodología. | Metodología ATL-PMO-009. |
| RAG + Contexto Fijo | Garantiza cumplimiento estricto de formatos (Gherkin, FARO-XXX). | Requiere mantenimiento manual del contexto fijo. | Estructura de Historias de Usuario y Backlog. |

*   **Decisión:** Modelo híbrido. La metodología (ATL-PMO-009) y el formato de historias/backlog van en contexto fijo. Las actas y el backlog actual van por RAG.
*   **Consecuencias:**
    *   **Positivas:** Asegura que las historias de usuario siempre sigan el formato "Como <rol>...".
    *   **Negativas:** Limitación en la cantidad de reglas que pueden incluirse en el contexto fijo.
    *   **Revisión:** Revisar si el contexto fijo satura la ventana de contexto del modelo.

**ADR-003: Política de abstención y permisos de documentos**

*   **Estado:** Aprobado
*   **Fecha:** 2026-12-15
*   **Decisores:** Equipo R3 · PMO Copilot
*   **Contexto:** Garantizar que el asistente no acceda a información sensible o fuera de alcance de Atlántica Logística.
*   **Opciones consideradas:**

| Opción | A favor | En contra | Evidencia |
| --- | --- | --- | --- |
| Acceso total a documentos | Facilita la resolución de cualquier consulta. | Riesgo de fuga de datos confidenciales no relacionados. | Clasificación "Interno" de ATL-PMO-009. |
| Abstención por clasificación | Protege la privacidad y cumple con normas de seguridad. | Puede limitar la capacidad de respuesta en casos complejos. | Clasificación de documentos de Atlántica Logística. |

*   **Decisión:** Política de abstención estricta. El asistente solo procesará documentos con clasificación "Interno" o inferior y relacionados con el Proyecto Faro 2.0.
*   **Consecuencias:**
    *   **Positivas:** Cumplimiento de normativas de seguridad de la información.
    *   **Negativas:** El asistente no podrá responder sobre documentos no proporcionados en el material.
    *   **Revisión:** Revisar anualmente la lista de documentos permitidos con la PMO.