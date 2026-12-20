# Matriz de Riesgos - Proyecto Faro-IA

## 1. Clasificación Preliminar del Caso de Uso

**Nivel de Riesgo: Riesgo Limitado**

El uso de Faro-IA para asistencia interna y generación de código se clasifica como riesgo limitado según la Política ATL-IA-003, requiriendo principalmente medidas de transparencia y supervisión humana, sin implicar decisiones automatizadas sobre personas ni datos sensibles críticos.

## 2. Tabla de Riesgos

| Riesgo | Categoría | Probabilidad (1-5) | Impacto (1-5) | Nivel | Controles |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **Fuga de datos confidenciales** | Privacidad | 3 | 5 | Alto | 1. Implementar filtrado de PII en la capa de entrada de Faro-IA.<br>2. Auditoría trimestral de logs de acceso a Faro-IA para detectar intentos de inyección de datos Restringidos (Política ATL-SEG-002). |
| **Generación de código vulnerable** | Seguridad | 4 | 4 | Alto | 1. Obligatoriedad de revisión humana y pruebas automatizadas (SAST/DAST) antes de integrar código generado (Política ATL-IA-003, punto 3.4).<br>2. Escaneo de dependencias en el pipeline de CI/CD. |
| **Alucinaciones en respuestas normativas** | Alucinación | 5 | 3 | Medio | 1. Exigencia de cita de fuente documental en todas las respuestas sobre normativa o contratos (Política ATL-IA-003, punto 3.6).<br>2. Validación cruzada por experto legal antes de uso externo. |
| **Sesgo en selección de candidatos** | Sesgo | 2 | 5 | Alto | 1. Prohibición absoluta de uso de IA para decisiones automatizadas de contratación (Política ATL-IA-003, punto 3.3).<br>2. Auditoría anual de los algoritmos de soporte a la decisión si se usan herramientas de screening. |
| **Ejecución no autorizada en producción** | Autonomía excesiva | 2 | 5 | Alto | 1. Bloqueo técnico de la capacidad de ejecución de cambios en entornos de producción por agentes IA (Política ATL-IA-003, punto 3.5).<br>2. Requiere aprobación humana explícita y registrada para cualquier despliegue. |
| **Uso de herramientas externas no aprobadas** | Seguridad | 3 | 4 | Medio | 1. Detección automática de tráfico hacia APIs de IA externas desde la red corporativa.<br>2. Formación obligatoria anual sobre la prohibición de introducir datos Confidenciales en servicios de terceros (Política ATL-IA-003, punto 2). |
| **Falta de transparencia al cliente** | Transparencia | 3 | 3 | Medio | 1. Implementación de aviso visual/verbal obligatorio cuando un cliente interactúa con un asistente IA (Política ATL-IA-003, punto 3.2).<br>2. Pruebas de usabilidad para verificar la claridad del aviso. |
| **Impacto ambiental por consumo energético** | Impacto ambiental | 4 | 2 | Bajo | 1. Monitoreo mensual del consumo energético de los servidores de Faro-IA.<br>2. Optimización de prompts y modelos para reducir latencia y consumo por consulta. |
| **Violación de propiedad intelectual** | Propiedad intelectual | 3 | 4 | Medio | 1. Revisión legal de los términos de servicio de los modelos base utilizados en Faro-IA.<br>2. Escaneo de código generado para detectar similitudes con repositorios externos protegidos. |
| **Coste excesivo por uso ineficiente** | Coste | 4 | 2 | Bajo | 1. Límites de tokens por usuario y por departamento configurados en Faro-IA.<br>2. Reporte mensual de costes por proyecto y análisis de ROI de las consultas IA. |