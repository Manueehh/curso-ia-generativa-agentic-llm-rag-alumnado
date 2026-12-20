# ADR-001: Estrategia de troceado de documentos para RAG

**Estado:** Aceptado
**Fecha:** 2026-12-15
**Decisores:** Equipo R2 · InfraPilot

## Contexto
Se requiere indexar 12 documentos de política y catálogo para la recuperación de información (RAG). Las pruebas iniciales muestran que el troceado por secciones (76 trozos) mantiene la integridad semántica, mientras que el troceado por caracteres (44 trozos) fragmenta tablas y apartados, generando recuperaciones incompletas o erróneas. El límite de tokens del modelo y la precisión de las consultas son críticos.

## Opciones consideradas

| Opción | A favor | En contra | Evidencia |
| :--- | :--- | :--- | :--- |
| **Troceado por secciones** | Mantiene la estructura lógica (tablas, listas). Los 76 trozos son manejables y contextuales. | Requiere definición manual de límites lógicos. | Las pruebas E2-01 a E2-05 muestran recuperaciones precisas de tablas y listas específicas. |
| **Troceado por caracteres (800 chars, 100 solape)** | Automatizable y rápido. | Fragmenta tablas y listas, perdiendo el contexto de las cabeceras. | Las pruebas indican que se cortan apartados por la mitad, generando recuperaciones irrelevantes o incompletas. |

## Decisión
Se adopta el **troceado por secciones lógicas**. Cada documento se divide en bloques temáticos (ej. "5. Cómputo", "Tabla de módulos") respetando los límites semánticos. Se ignorará el troceado por caracteres fijos.

## Consecuencias
- **Positivas:** Alta precisión en la recuperación de datos estructurados (tablas de costes, tipos de instancia). Menor ruido en las respuestas.
- **Negativas:** Mayor esfuerzo inicial de mantenimiento de los límites de troceado si se actualizan los documentos.
- **Revisión:** Se revisará si el volumen de trozos (76) supera la latencia aceptable o la memoria del contexto en el futuro.

---

# ADR-002: Fuentes de información para RAG, contexto fijo y herramientas

**Estado:** Aceptado
**Fecha:** 2026-12-15
**Decisores:** Equipo R2 · InfraPilot

## Contexto
El asistente debe distinguir entre información dinámica (consultas al catálogo/políticas vía RAG), información estática de sistema (instrucciones del prompt) y acciones externas (generación de código, registro de cambios). Es crucial no mezclar estas fuentes para evitar alucinaciones o violaciones de seguridad.

## Opciones consideradas

| Opción | A favor | En contra | Evidencia |
| :--- | :--- | :--- | :--- |
| **RAG para políticas y catálogo** | Permite mantener actualizadas las reglas sin reentrenar. | Latencia en la recuperación. | Las pruebas E2-01 a E2-05 demuestran que las políticas (ATL-INF-006) y módulos (ATL-INF-007) son complejas y cambian, requiriendo consulta precisa. |
| **Contexto fijo para instrucciones del agente** | Garantiza que las reglas de negocio (no aplicar cambios, nombre de variables) se cumplan siempre. | No se puede actualizar sin cambiar el prompt. | Las instrucciones del reto ("Nunca aplica cambios", "Escribe en español") son constantes y críticas. |
| **Herramientas para Terraform y Tickets** | Separa la generación de texto de la ejecución de acciones estructuradas. | Complejidad de integración. | La política ATL-OPS-008 exige registro formal de cambios y validación humana; no puede hacerse solo con texto. |

## Decisión
1. **RAG:** Se usará exclusivamente para consultar los documentos indexados (políticas ATL-INF-006, ATL-INF-007, ATL-OPS-008) y datos de catálogo.
2. **Contexto Fijo:** Se incluirá en el prompt del sistema las instrucciones operativas del agente (rol, restricciones de seguridad, formato de salida).
3. **Herramientas:** Se usarán funciones para generar el bloque de Terraform y crear la solicitud de cambio en el sistema de gestión, nunca para consultar políticas.

## Consecuencias
- **Positivas:** Claridad en la responsabilidad de cada componente. Seguridad reforzada (el agente no decide, solo propone y registra).
- **Negativas:** Mayor complejidad en la arquitectura del pipeline de inferencia.
- **Revisión:** Se revisará si el RAG es suficiente o se necesita un vector store específico para el catálogo de módulos debido a su estructura tabular densa.

---

# ADR-003: Política de abstención y permisos de documentos

**Estado:** Aceptado
**Fecha:** 2026-12-15
**Decisores:** Equipo R2 · InfraPilot

## Contexto
No todos los documentos indexados son relevantes para todas las consultas. Algunos documentos contienen información sensible o fuera de alcance para el rol de "Asistente de Plataforma". Se debe definir qué documentos se consultan y cuándo el agente debe abstenerse de responder o derivar.

## Opciones consideradas

| Opción | A favor | En contra | Evidencia |
| :--- | :--- | :--- | :--- |
| **Filtrado por relevancia y rol** | Reduce el ruido y evita alucinaciones con información irrelevante (ej. onboarding de RRHH). | Requiere lógica de filtrado adicional. | La prueba E2-05 muestra que documentos como "12_manual_onboarding.md" o "03_politica_uso_ia.md" son recuperados pero no aplicables a la infraestructura técnica directa. |
| **Acceso universal a todos los trozos** | Simplicidad de implementación. | Alto riesgo de revelar información no pertinente o confusa al usuario técnico. | Las pruebas E2-02 muestran que se recuperan documentos de proyectos estratégicos que no definen la infraestructura técnica. |

## Decisión
1. **Permisos:** El agente tiene permiso de lectura para los documentos técnicos: `06_politica_infraestructura_cloud.md`, `07_catalogo_modulos_terraform.md`, `08_procedimiento_gestion_cambios.md`.
2. **Abstención:** El agente debe abstenerse de usar información de documentos no técnicos (ej. `01_presentacion_empresa.md`, `12_manual_onboarding.md`) para definir recursos de infraestructura. Si una petición requiere información fuera de estos tres documentos (ej. detalles de un proyecto específico no definido en la política), el agente debe solicitar los datos faltantes al usuario, no inferirlos.
3. **Validación:** Si la política no cubre un caso, el agente debe proponer la opción más restrictiva o solicitar aprobación de la Oficina de Arquitectura, nunca asumir.

## Consecuencias
- **Positivas:** Cumplimiento estricto del alcance definido en ATL-INF-006. Menor riesgo de errores por información externa.
- **Negativas:** Posible fricción si el usuario espera respuestas sobre temas no técnicos desde la misma interfaz.
- **Revisión:** Se revisará si es necesario añadir un documento de "guía de proyectos activos" al contexto fijo si se repiten consultas sobre nombres de proyecto no estándar.