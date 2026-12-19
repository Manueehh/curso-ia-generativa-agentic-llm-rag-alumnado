# Matriz de Riesgos de Casos de Uso de IA

## Clasificación Preliminar

| Caso de Uso | Clasificación | Justificación |
|-------------|---------------|---------------|
| Asistente de desarrollo para revisión de código | Riesgo Mínimo | No afecta decisiones sobre personas ni involucra datos sensibles. |
| Asistente interno para redacción de documentación técnica | Riesgo Mínimo | Uso de IA para redacción de contenido interno, sin impacto en usuarios. |
| Chatbot de seguimiento de envíos para clientes | Riesgo Limitado | Interacción con clientes requiere transparencia. No implica toma de decisiones automatizadas. |
| Asistente para cálculo de tarifas | Riesgo Mínimo | Uso de IA para cálculo de precios, sin datos personales ni decisiones automatizadas. |
| Asistente para revisión de guía de estilo | Riesgo Mínimo | Aplicación de normas internas, sin datos sensibles ni toma de decisiones. |

## Matriz de Riesgos

| Riesgo | Categoría | Probabilidad | Impacto | Nivel | Controles |
|--------|-----------|--------------|---------|-------|-----------|
| Uso de IA en código fuente | Propiedad intelectual | 3 | 2 | Bajo | Revisión humana del código generado y verificación de licencias. |
| Generación de código con datos confidenciales | Privacidad | 2 | 4 | Bajo | Prohibición de introducir información Confidencial en herramientas no aprobadas. |
| Alucinación en respuestas de guía de estilo | Transparencia | 2 | 3 | Bajo | Citación de fuentes documentales y revisión humana de salidas. |
| Uso de IA en cálculo de tarifas | Sesgo | 2 | 3 | Bajo | Validación de algoritmos con datos históricos y auditoría de resultados. |
| Uso de IA en selección de candidatos | Decisiones sobre personas | 1 | 5 | Alto | No se permite uso de IA para selección automatizada. |
| Acceso no autorizado a entornos de IA | Seguridad | 3 | 3 | Medio | Requisito de MFA y control de acceso basado en roles. |
| Uso de IA en documentación técnica | Alucinación | 2 | 2 | Bajo | Verificación de fuentes y revisión por expertos. |
| Uso de IA en chatbots de clientes | Transparencia | 3 | 3 | Medio | Notificación clara a usuarios de que interactúan con IA. |
| Uso de IA en procesos de desarrollo | Autonomía excesiva | 2 | 2 | Bajo | Revisión humana previa a integración y ejecución de cambios. |
| Uso de IA en cálculo de tarifas | Impacto ambiental | 1 | 2 | Bajo | Evaluación de consumo energético de modelos de IA. |
| Uso de IA en documentación técnica | Coste | 2 | 2 | Bajo | Monitoreo de uso de recursos computacionales. |
| Uso de IA en selección de candidatos | Privacidad | 1 | 4 | Bajo | No se permite uso de IA para toma de decisiones automatizadas. |
| Uso de IA en cálculo de tarifas | Seguridad | 2 | 2 | Bajo | Uso de modelos internos en Faro-IA para evitar exposición de datos. |
| Uso de IA en chatbots de clientes | Sesgo | 2 | 2 | Bajo | Evaluación de respuestas para evitar sesgos de lenguaje. |
| Uso de IA en documentación técnica | Propiedad intelectual | 1 | 1 | Mínimo | Uso exclusivo de contenido interno y verificación de licencias. |