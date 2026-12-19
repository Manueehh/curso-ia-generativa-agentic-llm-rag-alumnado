# Matriz de Riesgos

## Clasificación Preliminar

**Riesgo mínimo**  
El caso de uso consiste en un asistente para la creación de infraestructura en lenguaje natural, sin tocar sistemas en producción ni tomar decisiones automatizadas. No implica procesamiento de datos personales ni uso de IA en decisiones críticas.

---

### Matriz de Riesgos

| Riesgo | Categoría | Probabilidad | Impacto | Nivel | Controles |
|--------|-----------|--------------|---------|-------|-----------|
| Uso de IA generativa con información confidencial | Privacidad | 3 | 4 | Medio | Se rechazan solicitudes con información Confidencial. Se valida que solo se use Faro-IA para datos Internos o Públicos. |
| Generación de código con IA sin revisión humana | Código generado | 2 | 3 | Bajo | Se requiere revisión humana del código generado antes de registrarse como propuesta. |
| Acceso no autorizado a entornos de infraestructura | Seguridad | 4 | 3 | Medio | Se restringe el acceso a Faro-IA a usuarios certificados. Se requiere MFA para cualquier acceso a sistemas. |
| Alucinación en descripción de recursos | Alucinación | 2 | 2 | Bajo | Se valida la propuesta contra el catálogo aprobado. Se limita la generación de recursos no existentes. |
| Uso de herramientas no aprobadas | Herramientas externas | 3 | 4 | Medio | Se rechazan solicitudes que mencionen herramientas externas no aprobadas. Se limita el uso a Faro-IA. |
| Propiedad intelectual de código generado | Propiedad intelectual | 1 | 2 | Bajo | Se asegura que el código generado cumpla con las políticas de licencia y no contenga información protegida. |
| Falta de transparencia en el uso de IA | Transparencia | 2 | 1 | Bajo | Se documenta claramente que el asistente es un agente de IA. |
| Impacto ambiental de infraestructura propuesta | Impacto ambiental | 2 | 2 | Bajo | Se evalúa el consumo de recursos de cada recurso propuesto. Se evitan instancias innecesarias. |
| Coste estimado incorrecto | Coste | 3 | 3 | Medio | Se valida el coste contra catálogo de precios. Se revisa manualmente el cálculo. |
| Uso de datos personales en entornos de desarrollo | Privacidad | 4 | 4 | Alto | Se asegura que los entornos de desarrollo no contengan datos personales reales. Se usan datos sintéticos. |
| Fallo en registro de solicitud de cambio | Autonomía excesiva | 2 | 3 | Bajo | Se registra cada solicitud en el sistema de gestión de cambios. Se requiere aprobación humana explícita. |
| Uso de IA para decisiones automatizadas de infraestructura | Autonomía excesiva | 1 | 1 | Mínimo | No se toman decisiones automatizadas. Todo cambio requiere aprobación humana. |
| Revisión humana insuficiente de propuesta | Transparencia | 3 | 2 | Bajo | Se exige revisión humana de cada propuesta antes de registrarse. |
| Uso de recursos no aprobados | Seguridad | 3 | 3 | Medio | Se valida que los recursos propuestos estén en el catálogo aprobado. Se rechazan recursos no listados. |
| Exposición de credenciales en propuesta | Secretos | 2 | 4 | Medio | Se evita incluir credenciales en la propuesta. Se usa el gestor de secretos corporativo. |
| Uso de IA para generar políticas o normativas | Verificación | 1 | 2 | Bajo | Se rechazan solicitudes que intenten generar normativas o políticas. Se limita a infraestructura. |
| Uso de IA para identificar vulnerabilidades | Seguridad | 2 | 3 | Bajo | Se limita el uso de IA a tareas de infraestructura, no a evaluación de seguridad. |
| Uso de IA para automatizar despliegues | Autonomía excesiva | 1 | 1 | Mínimo | No se ejecutan cambios en producción. Todo despliegue requiere aprobación humana. |
| Uso de IA para auditoría de logs | Privacidad | 2 | 2 | Bajo | Se evita el uso de IA para procesar logs que contengan datos personales. |
| Uso de IA para análisis de riesgos de infraestructura | Riesgo | 2 | 2 | Bajo | Se limita el análisis a recursos y costes. No se evalúan riesgos de seguridad o cumplimiento. |
| Uso de IA para generar documentación técnica | Transparencia | 1 | 1 | Mínimo | Se documenta claramente que el contenido fue generado por IA. |
| Uso de IA para calcular costes de infraestructura | Coste | 3 | 2 | Bajo | Se valida el cálculo contra catálogo de precios. Se revisa manualmente el resultado. |
| Uso de IA para identificar recursos de catálogo | Alucinación | 2 | 1 | Bajo | Se valida la propuesta contra el catálogo aprobado. Se evita la generación de recursos inexistentes. |
| Uso de IA para generar plantillas de infraestructura | Código generado | 1 | 1 | Mínimo | Se asegura que las plantillas sean verificables y no contengan información sensible. |
| Uso de IA para identificar entornos de producción | Seguridad | 2 | 2 | Bajo | Se evita el uso de IA para acceder a entornos de producción. Se limita a solicitudes de infraestructura. |
| Uso de IA para generar nombres de recursos | Alucinación | 1 | 1 | Mínimo | Se usa un sistema de nombres predefinido. Se evita la generación de nombres no válidos. |
| Uso de IA para identificar usuarios autorizados | Seguridad | 2 | 2 | Bajo | Se evita el uso de IA para identificar usuarios. Se usa el sistema de gestión de acceso. |
| Uso de IA para generar contratos de proveedores | Propiedad intelectual | 1 | 1 | Mínimo | Se evita el uso de IA para generar contratos. Se usan plantillas aprobadas. |
| Uso de IA para identificar datos sensibles | Privacidad | 2 | 2 | Bajo | Se evita el uso de IA para clasificar datos. Se usa el sistema de clasificación de información. |
| Uso de IA para generar alertas de seguridad | Seguridad | 1 | 1 | Mínimo | Se evita el uso de IA para generar alertas. Se usan sistemas de monitoreo aprobados. |
| Uso de IA para identificar vulnerabilidades de infraestructura | Seguridad | 1 | 1 | Mínimo | Se evita el uso de IA para evaluar vulnerabilidades. Se usan herramientas de seguridad aprobadas. |
| Uso de IA para generar informes de costes | Coste | 2 | 1 | Bajo | Se valida el informe contra catálogo de precios. Se revisa manualmente el contenido. |
| Uso de IA para identificar recursos de catálogo | Alucinación | 1 | 1 | Mínimo | Se valida la propuesta contra el catálogo aprobado. Se evita la generación de recursos inexistentes. |
| Uso de IA para generar plantillas de infraestructura | Código generado | 1 | 1 | Mínimo | Se asegura que las plantillas sean verificables y no contengan información sensible. |
| Uso de IA para identificar usuarios autorizados | Seguridad | 1 | 1 | Mínimo | Se evita el uso de IA para identificar usuarios. Se usa el sistema de gestión de acceso. |
| Uso de IA para generar contratos de proveedores | Propiedad intelectual | 1 | 1 | Mínimo | Se evita el uso de IA para generar contratos. Se usan plantillas aprobadas. |
| Uso de IA para identificar datos sensibles | Privacidad | 1 | 1 | Mínimo | Se evita el uso de IA para clasificar datos. Se usa el sistema de clasificación de información. |
| Uso de IA para generar alertas de seguridad | Seguridad | 1 | 1 | Mínimo | Se evita el uso de IA para generar alertas. Se usan sistemas de monitoreo aprobados. |
| Uso de IA para identificar vulnerabilidades de infraestructura | Seguridad | 1 | 1 | Mínimo | Se evita el uso de IA para evaluar vulnerabilidades. Se usan herramientas de seguridad aprobadas. |
| Uso de IA para generar informes de costes | Coste | 1 | 1 | Mínimo | Se valida el informe contra catálogo de precios. Se revisa manualmente el contenido. |