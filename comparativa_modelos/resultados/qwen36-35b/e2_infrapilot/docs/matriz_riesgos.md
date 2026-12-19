docs/matriz_riesgos.md

# Matriz de Riesgos - Asistente de Plataforma Atlántica Logística

## 1. Clasificación Preliminar

**Nivel de Riesgo: Riesgo Mínimo**

El sistema es un asistente interno para la gestión de infraestructura (IaC) que no toma decisiones automatizadas sobre personas ni clientes, y opera bajo supervisión humana explícita para la ejecución de cambios, cumpliendo con las buenas prácticas de la política ATL-IA-003.

## 2. Tabla de Riesgos

| Riesgo | Categoría | Probabilidad | Impacto | Nivel | Controles |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **Generación de código inseguro** | Seguridad | 3 | 5 | Alto | Validación automática del código Terraform generado contra políticas de seguridad (ej. no exponer puertos públicos) antes de la propuesta al usuario. |
| **Exposición de credenciales en logs** | Privacidad | 2 | 5 | Alto | Configuración estricta de los logs para excluir variables de entorno sensibles y secretos; revisión trimestral de accesos según ATL-SEG-002. |
| **Alucinación de recursos inexistentes** | Alucinación | 4 | 3 | Medio | El asistente debe restringirse estrictamente al catálogo de recursos aprobado; cualquier recurso no listado debe ser rechazado automáticamente. |
| **Sesgo en la selección de proveedores** | Sesgo | 2 | 2 | Bajo | Definición explícita en el prompt de criterios técnicos objetivos (coste, ubicación, compatibilidad) para evitar preferencias arbitrarias del modelo. |
| **Ejecución no autorizada de cambios** | Autonomía excesiva | 1 | 5 | Alto | El asistente nunca aplica cambios; genera solo el código y registra la solicitud de cambio para aprobación humana explícita (Regla 5, ATL-IA-003). |
| **Uso de modelos no aprobados** | Seguridad | 1 | 5 | Alto | Restricción técnica para que el asistente solo utilice Faro-IA (servidores internos) para procesar información Interna o Confidencial (ATL-IA-003). |
| **Falta de trazabilidad de la solicitud** | Transparencia | 2 | 3 | Medio | Registro obligatorio de la solicitud de cambio con ID único, usuario solicitante, fecha y propuesta generada para auditoría posterior. |
| **Coste imprevisto por mala estimación** | Coste | 3 | 4 | Medio | Cálculo del coste basado únicamente en tarifas oficiales del catálogo; presentación del desglose al usuario para validación antes de la aprobación. |
| **Violación de propiedad intelectual** | Propiedad Intelectual | 1 | 4 | Bajo | Verificación de que el código generado no incluya snippets protegidos de terceros; uso exclusivo de librerías y módulos aprobados por la empresa. |
| **Impacto ambiental por recursos ineficientes** | Impacto Ambiental | 2 | 2 | Bajo | Priorización en la propuesta de recursos con eficiencia energética certificada dentro del catálogo disponible, según criterios de sostenibilidad corporativa. |