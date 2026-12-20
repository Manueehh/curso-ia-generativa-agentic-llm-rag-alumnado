**ADR-001: Estrategia de troceado de documentos para RAG**

*   **Estado:** Aceptado
*   **Fecha:** 2026-12-15
*   **Decisores:** Oficina de Arquitectura, Equipo de Desarrollo
*   **Contexto:** Es necesario procesar la documentación técnica de Atlántica Logística para el sistema de recuperación aumentada (RAG). El objetivo es mantener la integridad semántica de las tablas y apartados.
*   **Opciones consideradas:**

| Opción | A favor | En contra | Evidencia |
| --- | --- | --- | --- |
| Troceado por secciones (Máx. 1.000 caracteres) | Mantiene la estructura lógica de los apartados. | Los 12 documentos generan 76 trozos, lo que puede fragmentar tablas largas. | Datos de troceado actuales. |
| Troceado por caracteres (800 con solape de 100) | Asegura que no se pierda contexto en los límites de corte. | Genera 44 trozos que cortan tablas y apartados por la mitad. | Datos de troceado actuales. |

*   **Decisión:** Se adopta la estrategia de troceado por secciones (máximo de unos 1.000 caracteres) para priorizar la coherencia de los apartados sobre la densidad de caracteres.
*   **Consecuencias:**
    *   **Positivas:** Mejor recuperación de contexto en reglas de negocio y guías de estilo.
    *   **Negativas:** Posible fragmentación en tablas muy extensas.
    *   **Revisión:** Si la precisión en la recuperación de tablas disminuye, se evaluará un troceado híbrido.

---

**ADR-002: Fuentes de datos para RAG, contexto fijo y herramientas**

*   **Estado:** Aceptado
*   **Fecha:** 2026-12-15
*   **Decisores:** Oficina de Arquitectura, Equipo de Desarrollo
*   **Contexto:** Definir cómo el asistente de desarrollo accede a la información para responder dudas sobre guías de estilo, arquitectura y cálculos de tarifas.
*   **Opciones consideradas:**

| Opción | A favor | En contra | Evidencia |
| --- | --- | --- | --- |
| Fuentes por RAG | Permite consultar toda la base de documentos (guías, arquitectura, procedimientos). | Riesgo de alucinación si el troceado es deficiente. | Pruebas de concepto con embeddinggemma. |
| Contexto fijo | Garantiza precisión absoluta en normas críticas (ej. `decimal.Decimal`). | No escala con el crecimiento de la documentación. | Guía de estilo ATL-DES-004. |
| Herramientas (Tool Use) | Permite ejecutar cálculos reales y leer archivos específicos. | Mayor latencia en la respuesta. | Capacidad de ejecución de pruebas y cálculo de tarifas. |

*   **Decisión:** Se utilizará un modelo híbrido: RAG para consultas generales de guías y arquitectura, contexto fijo para normas de cumplimiento crítico y herramientas para lectura de archivos y cálculo de tarifas.
*   **Consecuencias:**
    *   **Positivas:** Alta precisión en cálculos y cumplimiento de normas.
    *   **Negativas:** Complejidad en la orquestación de las llamadas a herramientas.
    *   **Revisión:** Revisar si la latencia de las herramientas afecta la experiencia de usuario.

---

**ADR-003: Política de abstención y permisos de documentos**

*   **Estado:** Aceptado
*   **Fecha:** 2026-12-15
*   **Decisores:** Oficina de Arquitectura, Seguridad de la Información
*   **Contexto:** Establecer límites de acceso para el asistente de IA sobre la documentación interna de Atlántica Logística.
*   **Opciones consideradas:**

| Opción | A favor | En contra | Evidencia |
| --- | --- | --- | --- |
| Acceso total a documentos internos | Facilita la resolución de dudas en cualquier área. | Riesgo de exposición de datos sensibles o secretos. | Clasificación "Interno" en guías. |
| Acceso restringido por etiquetas | Minimiza riesgos de seguridad. | Puede limitar la utilidad del asistente en áreas transversales. | Clasificación de documentos. |

*   **Decisión:** El asistente solo tendrá acceso a documentos con clasificación "Interno". Se prohíbe explícitamente el registro de datos personales completos o secretos en los logs de la pasarela Faro-IA.
*   **Consecuencias:**
    *   **Positivas:** Cumplimiento de políticas de seguridad y privacidad.
    *   **Negativas:** El asistente no podrá responder sobre documentos de clasificación superior o privados.
    *   **Revisión:** Revisar anualmente la lista de documentos permitidos según la clasificación de seguridad.