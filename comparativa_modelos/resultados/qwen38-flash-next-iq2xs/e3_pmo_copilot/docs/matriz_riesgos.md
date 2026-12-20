# docs/matriz_riesgos.md

## 1. Clasificación preliminar del caso de uso

**Clasificación:** Riesgo mínimo.

**Justificación:** El asistente se limita a procesar actas internas y generar borradores de documentación técnica (historias de usuario, informes) sin interactuar con clientes ni tomar decisiones automatizadas sobre personas, alineándose con el ejemplo de "Asistente interno para redactar documentación técnica" de la Política ATL-IA-003. Su impacto es bajo siempre que se mantenga la supervisión humana obligatoria para la confirmación de cambios en el backlog y la validación de riesgos.

## 2. Matriz de riesgos

| Riesgo | Categoría | Probabilidad (1-5) | Impacto (1-5) | Nivel | Controles |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **Inyección de datos Confidencial en IA externa** | Seguridad | 3 | 5 | Alto | Uso exclusivo de **Faro-IA** para información Interna/Confidencial. Bloqueo técnico de acceso a APIs de IA externas desde la red corporativa salvo excepciones aprobadas por el Comité de IA con contrato vigente. |
| **Alucinación en citas normativas o de contratos** | Alucinación | 4 | 4 | Alto | Configuración del asistente para exigir la **citación de la fuente documental** exacta en cualquier respuesta sobre normativa o datos de clientes (Regla 6 ATL-IA-003). Revisión humana obligatoria antes de incluir citas en informes oficiales. |
| **Modificación no autorizada del backlog** | Autonomía excesiva | 2 | 5 | Alto | Implementación de un flujo de trabajo donde el asistente **solo propone** cambios; la confirmación humana explícita y registrada es obligatoria para aplicar cualquier modificación al backlog (Regla 5 ATL-IA-003). |
| **Exposición de datos personales en logs o salidas** | Privacidad | 3 | 5 | Alto | Anonimización de datos personales en entornos de desarrollo/pruebas. Filtro automático en el asistente para detectar y redactar PII (datos personales) antes de generar informes. Cumplimiento de cifrado AES-256 en reposo y TLS 1.2+ en tránsito (ATL-SEG-002). |
| **Sesgo en la priorización de riesgos o historias** | Sesgo | 2 | 3 | Medio | Revisión por pares de las propuestas de priorización generadas por IA. Auditoría trimestral de las decisiones de riesgo escaladas por el asistente para detectar patrones discriminatorios o inconsistentes. |
| **Falta de transparencia en la autoría de documentos** | Transparencia | 4 | 2 | Medio | Marcaje automático de todos los borradores generados por IA con una etiqueta visible ("Borrador generado por Faro-IA"). Registro en el historial de la herramienta de quién solicitó la generación y quién la aprobó. |
| **Uso indebido de código generado para automatizar cambios** | Propiedad intelectual / Seguridad | 2 | 4 | Alto | El código generado por el asistente (si aplica a scripts de soporte) debe pasar por el mismo proceso de revisión y pruebas que el código humano (Regla 4 ATL-IA-003). Prohibición de integrar código generado directamente en producción sin aprobación de un desarrollador senior. |
| **Coste descontrolado por uso excesivo de tokens** | Coste | 3 | 2 | Bajo | Monitorización del consumo de recursos de Faro-IA por equipo. Establecimiento de límites de uso mensual por usuario. Revisión mensual por el PMO para ajustar el uso a las necesidades reales del proyecto. |
| **Dependencia excesiva en la IA para la toma de decisiones** | Autonomía excesiva | 3 | 3 | Medio | Formación obligatoria de 4 horas en uso responsable de la IA (certificación Ancla) para todos los usuarios. Recordatorios periódicos de que la IA es una herramienta de apoyo, no un decisor, especialmente en la escalada de riesgos. |
| **Incumplimiento de la retención de logs** | Seguridad / Cumplimiento | 2 | 4 | Alto | Configuración de los registros de actividad del asistente para que se conserven **400 días** y no contengan contraseñas ni datos personales completos, según la Política ATL-SEG-002. |