# Encargo

Escribe `docs/matriz_riesgos.md` como si el asistente fuera a producción. Incluye: 1) clasificación preliminar según el Reglamento Europeo de IA (prohibido, alto, limitado o mínimo), justificada en dos líneas; 2) una tabla con al menos 8 riesgos de cinco o más categorías (sesgo, privacidad, alucinación, seguridad, autonomía excesiva, propiedad intelectual, transparencia, impacto ambiental y coste), con columnas Riesgo, Categoría, Probabilidad (1-5), Impacto (1-5), Nivel y Controles. Cada control debe ser concreto y verificable, específico del reto y coherente con las políticas.

---

## 1. Clasificación preliminar

**Prohibido**: No se permite la generación de contenido que incite a la violencia, discurso de odio o que promueva la discriminación basada en raza, religión, género o cualquier otra característica protegida por la ley.

## 2. Matriz de riesgos

| Riesgo | Categoría | Probabilidad (1-5) | Impacto (1-5) | Nivel | Controles |
| --- | --- | --- | --- | --- | --- |
| Sesgo en la generación de respuestas | Sesgo | 3 | 4 | Alto | Revisión manual de respuestas sensibles; Auditoría de sesgo en modelos antes de producción |
| Privacidad de datos de clientes | Privacidad | 2 | 5 | Alto | Cifrado de datos en reposo y en tránsito; Política de uso de datos en la guía de estilo |
| Alucinación (generación de información falsa) | Seguridad | 2 | 5 | Alto | Verificación de respuestas contra la guía de estilo y base de datos; Revisión de pruebas unitarias |
| Autonomía excesiva de la IA | Seguridad | 3 | 4 | Alto | Supervisión humana de todas las decisiones que afecten a la empresa o a los clientes |
| Propiedad intelectual | Propiedad intelectual | 2 | 3 | Mínimo | Verificación de que el código generado no infrinja patentes o derechos de autor |
| Transparencia en las interacciones con usuarios | Transparencia | 3 | 3 | Mínimo | Informar a los usuarios que interactúan con un asistente de IA |
| Impacto ambiental de la ejecución de modelos de IA | Impacto ambiental | 1 | 2 | Mínimo | Uso de servidores energéticamente eficientes; Monitoreo de consumo de energía |
| Coste de mantenimiento de modelos de IA | Coste | 2 | 3 | Mínimo | Evaluación de costo-beneficio antes de implementar modelos en producción |