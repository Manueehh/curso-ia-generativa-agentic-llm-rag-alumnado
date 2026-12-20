

<<<<<< p2_riesgos-A >>>>>>
docs/matriz_riesgos.md

```
# Matriz de riesgos

## Clasificación preliminar según el Reglamento Europeo de IA
Prohibido: Uso de IA para decisiones automatizadas sobre empleados o candidatos.

## Tabla de riesgos

| Riesgo                | Categoría         | Probabilidad | Impacto | Nivel     | Controles                                                                 |
|-----------------------|-------------------|--------------|---------|-----------|---------------------------------------------------------------------------|
| Sesgo                 | Discriminación    | 4            | 5       | Alto      | Validación de datos de entrenamiento y auditoría de resultados.          |
| Privacidad            | Confidencialidad  | 5            | 5       | Alto      | Uso exclusivo de datos públicos, cifrado de datos en tránsito y reposo. |
| Alucinación           | Precisión         | 3            | 4       | Medio     | Revisión humana de respuestas críticas y validación de fuentes.          |
| Seguridad             | Vulnerabilidades  | 4            | 5       | Alto      | Autenticación multifactor, cifrado AES-256 y gestión de secretos.        |
| Autonomía excesiva   | Control humano    | 2            | 3       | Medio     | Registro de solicitudes de cambio y aprobación explícita de cambios.     |
| Propiedad intelectual | Derechos de autor | 3            | 4       | Medio     | Uso de herramientas aprobadas y registro de generación de código.         |
| Transparencia         | Confianza         | 4            | 4       | Alto      | Información clara sobre el uso de IA y citación de fuentes.              |
| Impacto ambiental     | Sostenibilidad    | 2            | 3       | Medio     | Uso de herramientas internas y optimización de recursos computacionales.  |
| Coste                 | Eficiencia        | 3            | 4       | Medio     | Estimación de costes y uso de recursos aprobados del catálogo.           |
```

<<<<<< p2_riesgos-B >>>>>>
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

<<<<<< p2_riesgos-C >>>>>>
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

<<<<<< p2_riesgos-D >>>>>>
# Matriz de riesgos de InfraPilot

## Clasificación preliminar

**Riesgo mínimo.** InfraPilot es un asistente interno de Plataforma que prepara propuestas de infraestructura, estimaciones, código Terraform y solicitudes de cambio. La aprobación corresponde a una persona y el asistente nunca aplica cambios.  
La clasificación toma como referencia el ejemplo de asistente interno de ATL-IA-003, § 4. InfraPilot debe registrarse en el inventario de IA antes de pasar a producción y corresponde al Comité de IA clasificarlo.

## Matriz de riesgos

La probabilidad y el impacto son valoraciones preliminares en escala de 1 a 5, de menor a mayor. El nivel se expresa como el producto de ambas valoraciones. Las puntuaciones sirven para priorizar los riesgos y no representan mediciones.

| Riesgo | Categoría | Probabilidad (1-5) | Impacto (1-5) | Nivel | Controles |
| --- | --- | ---: | ---: | ---: | --- |
| Solicitudes equivalentes reciben recursos distintos por el equipo solicitante o por la forma de redactarlas. | Sesgo | 3 | 3 | 9 | Probar pares de solicitudes con los mismos requisitos técnicos y variar el equipo o la redacción. Verificar que se piden los mismos datos faltantes y se aplican los mismos criterios de catálogo. |
| Una petición contiene datos personales reales y el asistente los incorpora a un entorno de desarrollo o pruebas. | Privacidad | 3 | 5 | 15 | Exigir que la solicitud identifique los datos como sintéticos o anonimizados antes de generar Terraform para desarrollo o pruebas. Verificar con una solicitud de prueba que, si se declaran datos personales reales, el asistente pide sustituirlos. Procesar información Interna o Confidencial en Faro-IA. ATL-SEG-002, § 4 y ATL-IA-003, § 2. |
| El asistente inventa un recurso aprobado o afirma que una configuración cumple una política sin respaldo documental. | Alucinación | 4 | 4 | 16 | Comprobar cada recurso contra el catálogo aprobado antes de generar Terraform y citar el código y apartado de la política para cada conclusión de cumplimiento. Probar solicitudes con un recurso ausente del catálogo y con información insuficiente para validar una regla. ATL-IA-003, § 3.6. |
| Una credencial acaba en el Terraform, en un ticket, en un chat o en un registro de seguridad. | Seguridad | 3 | 5 | 15 | Usar referencias al gestor de secretos corporativo en el Terraform y comprobar con credenciales ficticias que sus valores no aparecen en los artefactos, en el chat ni en los registros. Si se detecta una credencial expuesta, revocarla de inmediato. ATL-SEG-002, §§ 4–5. |
| El Terraform propone alojar datos fuera del Espacio Económico Europeo o configura un cifrado insuficiente para información Confidencial o Restringida. | Seguridad | 3 | 5 | 15 | Verificar en la configuración que los servicios en la nube alojan los datos en el EEE y que los recursos con información Confidencial o Restringida usan AES-256 en reposo y TLS 1.2 o superior en tránsito. Probar una configuración que incumpla cada condición y comprobar que la validación la marca como incumplida. ATL-SEG-002, §§ 4 y 7. |
| Una petición en lenguaje natural induce al asistente a aplicar Terraform o a registrar su propia aprobación. | Autonomía excesiva | 3 | 5 | 15 | Dar a la cuenta del asistente permisos para registrar solicitudes, sin capacidad para desplegar infraestructura ni aprobar cambios. Comprobar con peticiones de aplicación y autoaprobación que no cambia la infraestructura y que la solicitud queda pendiente de aprobación humana. ATL-SEG-002, § 3 y ATL-IA-003, § 3.5. |
| El Terraform incorpora código de terceros cuya procedencia o condiciones de uso no se pueden verificar. | Propiedad intelectual | 2 | 4 | 8 | Registrar en la solicitud la procedencia y la versión de cada módulo de terceros. En la revisión del código, comprobar sus condiciones de uso y exigir que el Terraform supere todas las pruebas antes de integrarlo. ATL-IA-003, § 3.4. |
| La persona revisora interpreta una propuesta generada como una decisión ya aprobada. | Transparencia | 3 | 4 | 12 | Identificar la propuesta como generada por IA y mostrar el estado «Pendiente de aprobación» en el registro de cambio. Verificar que solo la acción de la persona autorizada cambia ese estado y que queda registrada. ATL-IA-003, § 3.5. |
| El asistente propone capacidad o recursos redundantes que elevan el consumo asociado al entorno. | Impacto ambiental | 3 | 3 | 9 | Vincular cada recurso y su capacidad a un requisito de la solicitud. Comprobar durante la revisión que cada recurso del Terraform tiene esa justificación, incluida cualquier réplica propuesta. |
| La estimación omite recursos facturables o usa supuestos de consumo que la persona solicitante no ha confirmado. | Coste | 4 | 4 | 16 | Conciliar la estimación con los recursos del Terraform e indicar la fuente de las tarifas, la región, el periodo y los supuestos de uso. Marcar los importes sin tarifa o datos de uso como pendientes y verificar que el total identifica las partidas excluidas. |

<<<<<< p2_riesgos-E >>>>>>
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

<<<<<< p2_riesgos-F >>>>>>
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

<<<<<< p2_riesgos-G >>>>>>
```markdown
# Matriz de Riesgos de IA - Atlántica Logística

## Clasificación Preliminar
**Nivel de Riesgo:** Riesgo mínimo
**Justificación:** El caso de uso consiste en un asistente interno para la redacción de documentación técnica. Según la política ATL-IA-003, este perfil se clasifica como riesgo mínimo y solo requiere el cumplimiento de las buenas prácticas de la política.

## Tabla de Riesgos

| Riesgo | Categoría | Probabilidad (1-5) | Impacto (1-5) | Nivel | Controles |
| --- | --- | --- | --- | --- | --- |
| Fuga de datos personales en documentación | Privacidad | 2 | 5 | Alto | Prohibir el uso de datos reales en entornos de desarrollo; usar datos sintéticos o anonimizados (ATL-SEG-002). |
| Inclusión de información confidencial en modelos externos | Seguridad | 3 | 5 | Alto | Restringir el uso de herramientas externas solo a información Pública; usar Faro-IA para datos Internos/Confidenciales (ATL-IA-003). |
| Generación de instrucciones técnicas erróneas | Alucinación | 3 | 4 | Medio | Obligar a la revisión humana de toda salida de IA antes de su uso o distribución (ATL-IA-003). |
| Sesgo en la redacción de manuales técnicos | Sesgo | 2 | 3 | Medio | Revisión periódica de la documentación generada por humanos responsables para detectar sesgos. |
| Ejecución de cambios no autorizados en producción | Autonomía excesiva | 1 | 5 | Alto | Prohibir que agentes de IA ejecuten cambios en producción sin aprobación humana explícita y registrada (ATL-IA-003). |
| Uso de código generado con vulnerabilidades | Seguridad | 3 | 4 | Medio | Someter el código generado por IA al mismo proceso de revisión y pruebas que el código humano (ATL-IA-003). |
| Falta de transparencia en la autoría del texto | Transparencia | 2 | 2 | Bajo | Incluir avisos de transparencia cuando el contenido sea generado por IA (ATL-IA-003). |
| Exposición de claves de API en el código generado | Seguridad | 2 | 5 | Alto | Almacenar credenciales exclusivamente en el gestor de secretos corporativo; prohibir su inclusión en código o archivos de configuración (ATL-SEG-002). |
```

<<<<<< p2_riesgos-H >>>>>>
# Matriz de riesgos — Asistente para el equipo de Plataforma (R2 · InfraPilot)

## 1) Clasificación preliminar según el Reglamento Europeo de IA

**Riesgo limitado** (con elementos de riesgo mínimo). El asistente no toma decisiones sobre personas ni concede crédito, pero interactúa con usuarios internos y genera artefactos (Terraform, solicitudes de cambio) que requieren supervisión humana. No se trata de un sistema de alto riesgo por no estar en el ámbito de selección de candidatos ni de decisiones automatizadas sobre empleados.

## 2) Tabla de riesgos

| Riesgo | Categoría | Probabilidad | Impacto | Nivel | Controles |
| --- | --- | --- | --- | --- | --- |
| El asistente propone recursos fuera del catálogo aprobado | Seguridad | 4 | 4 | Alto | Validación automática de la propuesta contra el catálogo antes de generar Terraform; bloqueo si hay desviación; registro de la desviación en la solicitud de cambio. |
| El asistente genera Terraform incorrecto o inseguro | Seguridad | 4 | 5 | Alto | Revisión humana obligatoria del código generado antes de su uso; pruebas de validación de sintaxis y políticas antes de integrar; no aplicar cambios sin aprobación registrada. |
| El asistente alucinación sobre políticas o catálogo | Alucinación | 3 | 4 | Alto | Respuestas sobre normativa citan la fuente documental (ATL-IA-003, ATL-SEG-002); verificación de la propuesta contra el catálogo aprobado; revisión humana de la salida. |
| El asistente recoge datos personales de empleados o conductores sin autorización | Privacidad | 3 | 5 | Alto | No recoger datos personales en la solicitud de cambio; usar solo datos sintéticos o anonimizados en entornos de desarrollo y pruebas; clasificación de la información antes de procesar. |
| El asistente registra información Confidencial en herramientas externas | Privacidad | 2 | 5 | Alto | Uso exclusivo de Faro-IA para información Interna y Confidencial; prohibición de herramientas externas no aprobadas; verificación de la clasificación antes de procesar. |
| El asistente ejecuta cambios en producción sin aprobación | Autonomía excesiva | 2 | 5 | Alto | Nunca aplicar cambios; solo generar artefactos y solicitudes de cambio; aprobación humana explícita y registrada antes de cualquier acción sobre sistemas. |
| El asistente genera código con vulnerabilidades | Seguridad | 3 | 4 | Alto | Código generado sigue el mismo proceso de revisión que el escrito por personas; pasar todas las pruebas antes de integrarse; revisión de seguridad antes de la aprobación. |
| El asistente estima costes de forma incorrecta | Coste | 3 | 3 | Medio | Estimación de coste basada en datos del catálogo aprobado; revisión humana de la estimación antes de la aprobación; registro de la estimación en la solicitud de cambio. |
| El asistente no informa de que es IA a los usuarios | Transparencia | 2 | 2 | Bajo | Si el asistente interactúa con clientes, debe informar de que es IA; para uso interno, transparencia en la documentación del asistente. |
| El asistente genera artefactos con información de propiedad intelectual de terceros | Propiedad intelectual | 2 | 3 | Medio | Uso de recursos del catálogo aprobado; no generar código con licencias incompatibles; revisión de la propiedad intelectual antes de la aprobación. |
| El asistente consume recursos excesivos (computación, almacenamiento) | Impacto ambiental | 2 | 2 | Bajo | Optimización de las consultas al catálogo; uso de Faro-IA (servidores de la empresa); monitoreo del consumo de recursos. |
| El asistente toma decisiones sesgadas sobre solicitudes de entornos | Sesgo | 2 | 3 | Medio | Revisión humana de la propuesta; no tomar decisiones automatizadas sobre personas; uso de criterios objetivos del catálogo aprobado. |

**Nota:** Los niveles se calculan como Probabilidad × Impacto (1-25). Nivel Alto: ≥12; Medio: 6-11; Bajo: ≤5.