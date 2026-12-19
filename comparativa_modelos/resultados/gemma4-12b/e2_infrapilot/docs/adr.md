**ADR-001: Estrategia de troceado de documentos**

**Estado:** Aprobado
**Fecha:** 2026-12-15
**Decisores:** Equipo R2 · InfraPilot
**Contexto:** El material proporcionado (ej. políticas y catálogos) contiene tablas y estructuras jerárquicas que se fragmentan incorrectamente con métodos estándar, perdiendo la integridad de las reglas de infraestructura.
**Opciones consideradas:**

| Opción | A favor | En contra | Evidencia |
| --- | --- | --- | --- |
| Troceado por secciones (máx. 1.000 caracteres) | Mantiene la coherencia de los apartados y títulos. | Los documentos resultantes dan 76 trozos, lo que puede diluir el contexto en consultas específicas. | Datos de troceado: 76 trozos por secciones. |
| Troceado por caracteres (800 con solape de 100) | Mayor granularidad para búsquedas de palabras clave. | Corta tablas y apartados por la mitad, rompiendo la lógica de la política. | Datos de troceado: 44 trozos por caracteres. |

**Decisión:** Se adopta la estrategia de troceado por secciones.
**Consecuencias:**
- **Positivas:** Preserva la integridad de las tablas de costes y tipos de instancia.
- **Negativas:** Mayor volumen de fragmentos (76 vs 44) puede aumentar el ruido en la recuperación.
- **Revisión:** Si la precisión en la recuperación de tablas disminuye, se evaluará un troceado híbrido con metadatos de sección.

---

**ADR-002: Clasificación de fuentes (RAG, Contexto Fijo, Herramientas)**

**Estado:** Aprobado
**Fecha:** 2026-12-15
**Decisores:** Equipo R2 · InfraPilot
**Contexto:** Es necesario definir cómo el asistente accede a la información para garantizar que no invente recursos ni costes.
**Opciones consideradas:**

| Opción | A favor | En contra | Evidencia |
| --- | --- | --- | --- |
| RAG para todos los documentos | Permite escalar la base de conocimientos fácilmente. | Puede recuperar fragmentos de políticas obsoletas o irrelevantes. | Material de política y catálogo es extenso. |
| Contexto fijo para políticas y catálogo | Garantiza que las reglas de infraestructura (ATL-INF-006/007) estén siempre presentes. | Limita la ventana de contexto para peticiones complejas. | Documentos de política y catálogo son de tamaño manejable. |

**Decisión:** Las políticas (ATL-INF-006) y el catálogo (ATL-INF-007) se incluirán como contexto fijo. El procedimiento de cambios (ATL-OPS-008) y logs de peticiones se gestionarán mediante RAG.
**Consecuencias:**
- **Positivas:** Mayor precisión en la validación de reglas y costes.
- **Negativas:** Consumo de tokens más elevado por cada interacción.
- **Revisión:** Si el coste de tokens es excesivo, se moverá el catálogo a RAG con filtrado por metadatos.

---

**ADR-003: Política de abstención y permisos de documentos**

**Estado:** Aprobado
**Fecha:** 2026-12-15
**Decisores:** Equipo R2 · InfraPilot
**Contexto:** El asistente debe operar bajo restricciones estrictas de seguridad y cumplimiento de la política de infraestructura.
**Opciones consideradas:**

| Opción | A favor | En contra | Evidencia |
| --- | --- | --- | --- |
| Acceso total a todos los documentos | Facilita la resolución de peticiones complejas. | Riesgo de filtrar información sensible o aplicar cambios no autorizados. | Política ATL-INF-006 prohíbe cambios manuales. |
| Abstención en acciones de ejecución | Garantiza que la IA nunca aplique cambios directamente. | El usuario podría frustrarse si la IA no "hace" el despliegue. | Política ATL-OPS-008: La IA no puede aplicar cambios. |

**Decisión:** El asistente tendrá permiso de lectura sobre los documentos proporcionados pero tendrá una política de abstención absoluta sobre la ejecución de cambios. Solo generará Terraform y registrará solicitudes.
**Consecuencias:**
- **Positivas:** Cumplimiento total de la seguridad de Atlántica Logística.
- **Negativas:** El usuario debe realizar el paso final de ejecución manualmente o vía pipeline.
- **Revisión:** Si se requiere automatización, se deberá integrar con un sistema de aprobación humana (CAB) antes de la ejecución.