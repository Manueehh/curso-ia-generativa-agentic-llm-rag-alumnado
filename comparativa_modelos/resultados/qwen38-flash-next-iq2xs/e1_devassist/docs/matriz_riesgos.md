# docs/matriz_riesgos.md

## 1. Clasificación preliminar del caso de uso

**Clasificación:** Riesgo mínimo.

**Justificación:**
El asistente DevAssist es una herramienta interna para el equipo de desarrollo, no interactúa con clientes ni toma decisiones automatizadas sobre personas, alineándose con el ejemplo de "Asistente interno para redactar documentación técnica" de la política ATL-IA-003. Su uso se limita a soporte técnico y revisión de código, sin afectar derechos fundamentales ni servicios públicos.

## 2. Matriz de riesgos

| Riesgo | Categoría | Probabilidad (1-5) | Impacto (1-5) | Nivel | Controles |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **Introducción de datos Confidencial en IA externa** | Privacidad | 3 | 5 | Alto | Uso exclusivo de **Faro-IA** para código fuente y datos internos. Bloqueo técnico de acceso a APIs de IA externas desde entornos de desarrollo. Formación obligatoria (4h) en el portal Ancla antes de conceder acceso. |
| **Código generado con vulnerabilidades de seguridad** | Seguridad | 4 | 4 | Alto | Revisión humana obligatoria de todo código generado antes de la integración (Regla 3.4 ATL-IA-003). Ejecución de pruebas unitarias y de seguridad estáticas (SAST) en el pipeline CI/CD. Prohibición de usar credenciales reales en prompts. |
| **Alucinación en recomendaciones de arquitectura** | Alucinación | 3 | 3 | Medio | Exigencia de citar fuentes documentales (guías de estilo, arquitectura de referencia) en cada respuesta (Regla 3.6 ATL-IA-003). Validación cruzada por un arquitecto senior antes de aplicar cambios estructurales. |
| **Sesgo en la revisión de código o pruebas** | Sesgo | 2 | 3 | Medio | Auditoría trimestral de las respuestas del asistente para detectar patrones discriminatorios o sesgos técnicos injustificados. Diversificación de los conjuntos de datos de entrenamiento internos (si aplica) y revisión de los casos límite. |
| **Ejecución accidental de cambios en producción** | Autonomía excesiva | 2 | 5 | Alto | Configuración del agente en modo "solo lectura" para repositorios y entornos de producción. Aprobación humana explícita y registrada para cualquier acción de despliegue o modificación de configuración (Regla 3.5 ATL-IA-003). |
| **Infracción de propiedad intelectual en código sugerido** | Propiedad intelectual | 2 | 4 | Alto | Uso de licencias compatibles con la política interna. Escaneo de licencias en el código generado antes de la fusión. Prohibición de copiar código protegido de fuentes externas no licenciadas. |
| **Falta de transparencia en la autoría del código** | Transparencia | 3 | 2 | Bajo | Etiquetado automático de los commits generados por IA en el repositorio. Documentación clara en los tickets de desarrollo indicando que el código fue asistido por IA. |
| **Consumo excesivo de recursos computacionales** | Impacto ambiental y coste | 3 | 2 | Bajo | Monitorización del uso de tokens y recursos de Faro-IA. Establecimiento de límites de uso por usuario y equipo. Revisión mensual de costes por el Comité de IA. |
| **Exposición de secretos en logs o prompts** | Seguridad | 3 | 5 | Alto | Prohibición absoluta de incluir claves API, contraseñas o tokens en los prompts (Política ATL-SEG-002, Sección 5). Uso del gestor de secretos corporativo. Escaneo automático de prompts y respuestas para detectar patrones de secretos. |
| **Dependencia excesiva del asistente para tareas críticas** | Autonomía excesiva | 3 | 3 | Medio | Formación continua en buenas prácticas de desarrollo. Establecimiento de métricas de calidad de código que no dependan solo de la aprobación del asistente. Rotación de tareas para evitar la atrofia de habilidades del equipo. |