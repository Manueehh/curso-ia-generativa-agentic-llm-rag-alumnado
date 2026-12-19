# docs/matriz_riesgos.md

## 1. Clasificación preliminar según el Reglamento Europeo de IA

**Clasificación:** Riesgo limitado.

**Justificación:** El sistema es un asistente interno que genera propuestas y código, pero no toma decisiones automatizadas sobre personas ni aplica cambios sin aprobación humana explícita (Regla 5 de ATL-IA-003). Al ser una herramienta de productividad interna, no requiere transparencia hacia clientes externos, pero sí supervisión humana y registro en el inventario de IA.

## 2. Matriz de riesgos

| Riesgo | Categoría | Probabilidad (1-5) | Impacto (1-5) | Nivel | Controles |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **Alucinación de recursos no aprobados** | Alucinación | 3 | 4 | Alto | Validación automática contra el catálogo de recursos aprobados antes de generar Terraform. Bloqueo de la propuesta si el recurso no existe en el catálogo. |
| **Exposición de secretos en código generado** | Seguridad | 2 | 5 | Crítico | Escaneo estático (SAST) del código Terraform generado para detectar cadenas literales de claves o tokens. Integración obligatoria con el gestor de secretos corporativo (ATL-SEG-002, Sec. 5). |
| **Aplicación no autorizada de cambios** | Autonomía excesiva | 2 | 5 | Crítico | El asistente solo genera el artefacto y la solicitud de cambio; nunca ejecuta `terraform apply`. Requiere aprobación humana explícita y registrada en el sistema de tickets (ATL-IA-003, Regla 5). |
| **Uso de datos personales en entornos de prueba** | Privacidad | 3 | 4 | Alto | Validación de que los datos de entrada para la solicitud no contengan PII. Uso obligatorio de datos sintéticos o anonimizados si se requieren para pruebas de validación (ATL-SEG-002, Sec. 4). |
| **Falta de transparencia en la interacción** | Transparencia | 1 | 2 | Bajo | Identificación clara en la interfaz de que el asistente es una IA y no un humano. Registro de todas las interacciones para auditoría (ATL-IA-003, Regla 2). |
| **Sesgo en la estimación de costes** | Sesgo | 2 | 3 | Medio | Comparación de la estimación de la IA con precios históricos de solicitudes similares. Revisión humana obligatoria de la propuesta de coste antes de la aprobación final. |
| **Infracción de propiedad intelectual en código** | Propiedad intelectual | 1 | 3 | Medio | Revisión del código generado por un desarrollador humano antes de su integración. Verificación de que no se copian fragmentos protegidos de repositorios externos no licenciados (ATL-IA-003, Regla 4). |
| **Acceso no autorizado a información Confidencial** | Seguridad | 2 | 5 | Crítico | Uso exclusivo de Faro-IA (servidores internos) para procesar solicitudes que contengan información Interna o Confidencial. Prohibición de uso de IA externa para estos datos (ATL-IA-003, Sec. 2). |
| **Desviación de la política de seguridad** | Seguridad | 2 | 4 | Alto | Validación automática de que el código Terraform cumple con los requisitos de cifrado (AES-256 en reposo, TLS 1.2+ en tránsito) y retención de logs (400 días) según ATL-SEG-002. |
| **Coste excesivo por recursos innecesarios** | Coste | 3 | 3 | Medio | Límites de presupuesto por solicitud definidos en la política. Alerta automática si la estimación supera el umbral establecido para el tipo de entorno solicitado. |