ADR-001 · Estrategia de troceado

**Estado:** Propuesta
**Fecha:** 2026-12-15
**Decisores:** Equipo R3 · PMO Copilot

**Contexto**
El corpus de datos del proyecto Faro 2.0 consta de 12 documentos que generan 76 trozos por secciones (máx. 1.000 caracteres) y 44 por caracteres (800 con solape de 100). El troceado por caracteres corta tablas y apartados por la mitad, lo que degrada la precisión de la recuperación en RAG para elementos estructurados como el backlog o los informes de estado.

**Opciones consideradas**

| Opción | A favor | En contra | Evidencia |
| --- | --- | --- | --- |
| 1. Troceado por secciones semánticas (actual) | Preserva la integridad de tablas y listas (ej. actas, backlog). Reduce el ruido en la recuperación. | Genera más trozos (76 vs 44), aumentando ligeramente el coste de embeddings y latencia. | Los datos muestran que el troceado por caracteres fragmenta elementos críticos como las tablas de semáforos y riesgos. |
| 2. Troceado por caracteres con solape | Menor número de trozos (44), menor coste computacional. | Fragmenta tablas y listas, haciendo imposible recuperar criterios de aceptación o decisiones completas sin contexto perdido. | La prueba de concepto indica que se cortan apartados por la mitad, afectando a la precisión de respuestas estructuradas. |

**Decisión**
Se mantiene el troceado por secciones semánticas (Opción 1). La integridad de los datos estructurados (backlog, actas, informes) es prioritaria para la correcta generación de historias de usuario y detección de riesgos.

**Consecuencias**
- Positivas: Recuperación precisa de criterios Gherkin, decisiones y riesgos escalados.
- Negativas: Mayor volumen de embeddings y ligero aumento de latencia en la consulta.
- Revisión: Si el coste de inferencia supera el umbral definido, se evaluará un troceado híbrido que mantenga las secciones estructuradas intactas y trocee el texto narrativo por caracteres.

---

ADR-002 · Fuentes de datos para RAG, contexto fijo y herramientas

**Estado:** Aprobada
**Fecha:** 2026-12-15
**Decisores:** Equipo R3 · PMO Copilot

**Contexto**
El asistente debe convertir actas en acciones/historias, mantener el backlog con confirmación humana, detectar riesgos y redactar informes. Se requiere definir qué información se recupera dinámicamente (RAG), qué se inyecta como contexto fijo y qué se gestiona mediante herramientas externas.

**Opciones consideradas**

| Opción | A favor | En contra | Evidencia |
| --- | --- | --- | --- |
| 1. RAG para todo el corpus | Flexibilidad máxima para responder a preguntas ad-hoc. | Alto riesgo de alucinación si no se filtra por tipo de documento. Latencia variable. | El método requiere precisión y cero relleno; la alucinación es inaceptable para acciones y riesgos. |
| 2. Contexto fijo para metodología y herramientas; RAG para documentos de proyecto | Garantiza el cumplimiento de la metodología (formato historias, DoR, DoD, semáforos). RAG solo para datos volátiles (actas, backlog actual). | Requiere mantenimiento manual del contexto fijo si la metodología cambia. | La metodología (09_metodologia_proyectos.md) es estable y define reglas estrictas que no deben depender de la recuperación semántica. |

**Decisión**
- **Contexto fijo:** Metodología de gestión de proyectos (09_metodologia_proyectos.md), incluyendo formato de historias, criterios de semáforo, umbrales de riesgo y estructura del informe semanal.
- **RAG (Recuperación por Similitud):** Actas de reunión recientes y backlog.json. Se usa para extraer acciones, estados actuales y riesgos específicos del proyecto.
- **Herramienta:** La herramienta de seguimiento corporativa (simulada por el JSON del backlog) se consulta directamente para cambios en el estado de las historias, no mediante RAG, para garantizar la precisión del dato.

**Consecuencias**
- Positivas: Cumplimiento estricto de la metodología. Datos de estado precisos.
- Negativas: Si la metodología cambia, el contexto fijo debe actualizarse manualmente.
- Revisión: Si la frecuencia de cambios en la metodología aumenta, se moverá a RAG con validación estricta.

---

ADR-003 · Política de abstención y permisos de documentos

**Estado:** Aprobada
**Fecha:** 2026-12-15
**Decisores:** Equipo R3 · PMO Copilot

**Contexto**
El asistente maneja datos internos de Atlántica Logística, incluyendo información de clientes (Nortia Supermercados) y datos personales (matrículas, nombres de conductores). Se debe definir qué información puede generar el asistente y qué debe abstenerse de procesar o revelar.

**Opciones consideradas**

| Opción | A favor | En contra | Evidencia |
| --- | --- | --- | --- |
| 1. Acceso total a todos los documentos | Máxima utilidad para el PMO. | Riesgo de filtración de datos confidenciales (PII) o información sensible del cliente. | El acta del 10/11 menciona que la matrícula y el nombre del conductor son datos confidenciales. |
| 2. Abstención en datos personales y clientes externos; acceso interno solo | Cumplimiento de privacidad y seguridad. Reduce riesgo de exposición de datos sensibles. | Limita la capacidad de generar historias que involucren directamente a datos de clientes si no están anonimizados. | La metodología exige precisión y uso solo de datos facilitados; los datos personales están clasificados como confidenciales. |

**Decisión**
- **Acceso permitido:** Documentos internos de la empresa (metodología, informes de estado, actas internas) siempre que no contengan PII (Información de Identificación Personal) o datos de clientes sin anonimizar.
- **Abstención:** El asistente no generará, extraerá ni procesará datos personales identificables (nombres de conductores, matrículas, datos de contacto personales de clientes) ni información financiera sensible no autorizada. Si un documento contiene estos datos, se ignorarán en la salida del asistente.
- **Permisos:** Solo el jefe de proyecto y el responsable de producto pueden confirmar cambios en el backlog. El asistente actúa como sugerente, no como ejecutor directo sin validación humana.

**Consecuencias**
- Positivas: Cumplimiento normativo de privacidad. Reducción de riesgo de fuga de datos.
- Negativas: Posible necesidad de anonimización previa de documentos por parte del equipo humano antes de la ingestión.
- Revisión: Si se detectan intentos de extracción de datos sensibles, se revisará la política de filtrado de salida.