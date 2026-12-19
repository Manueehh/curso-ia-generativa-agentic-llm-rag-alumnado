# Encargo

Escribe `docs/matriz_riesgos.md` como si el asistente fuera a producción. Incluye: 1) clasificación preliminar según el Reglamento Europeo de IA (prohibido, alto, limitado o mínimo), justificada en dos líneas; 2) una tabla con al menos 8 riesgos de cinco o más categorías (sesgo, privacidad, alucinación, seguridad, autonomía excesiva, propiedad intelectual, transparencia, impacto ambiental y coste), con columnas Riesgo, Categoría, Probabilidad (1-5), Impacto (1-5), Nivel y Controles. Cada control debe ser concreto y verificable, específico del reto y coherente con las políticas.

---

## 1. Clasificación preliminar

**Prohibido**: No se permite la generación de contenido que incite a la violencia o que promueva la discriminación, ya que viola los principios éticos y legales establecidos en el Reglamento Europeo de IA.

## 2. Matriz de riesgos

| Riesgo | Categoría | Probabilidad (1-5) | Impacto (1-5) | Nivel | Controles |
| --- | --- | --- | --- | --- | --- |
| Generación de información falsa o engañosa | Sesgo | 2 | 5 | Alto | Revisión manual de salida por persona responsable antes de envío |
| Violación de privacidad de datos de clientes | Privacidad | 3 | 5 | Alto | Cifrado de datos en reposo y en tránsito, cumplimiento de políticas de datos |
| Producción de contenido inapropiado o ofensivo | Sesgo | 3 | 4 | Alto | Moderación de contenido antes de salida, cumplimiento de política de lenguaje |
| Falsos positivos en procesos críticos | Seguridad | 2 | 5 | Alto | Validación de salida por persona responsable, seguimiento de cambios |
| Decisiones automatizadas sin supervisión | Autonomía excesiva | 3 | 5 | Alto | Supervisión humana obligatoria, registro de decisiones |
| Uso de contenido generado por IA en documentos legales sin revisión | Propiedad intelectual | 2 | 5 | Alto | Revisión de salida por experto en derecho, registro de documentos |
| Generación de contenido que infrinja derechos de autor | Propiedad intelectual | 3 | 4 | Alto | Verificación de licencias y derechos de uso, citación de fuentes |
| Falta de transparencia en el proceso de generación | Transparencia | 3 | 3 | Alto | Información clara sobre origen de contenido, registro de procesos |
| Impacto ambiental de la generación de grandes volúmenes de contenido | Impacto ambiental | 2 | 2 | Mínimo | Optimización de recursos, uso de servidores eficientes |
| Coste de implementación y mantenimiento de sistemas de IA | Coste | 4 | 3 | Alto | Evaluación de costo-beneficio, priorización de proyectos |