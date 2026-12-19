# ADR-001: Estrategia de troceado de documentos

**Estado:** Aceptado
**Fecha:** 2026-12-15
**Decisores:** Equipo R2 · InfraPilot

## Contexto
El sistema debe recuperar información precisa de políticas y catálogos técnicos para validar solicitudes de infraestructura. Los datos de prueba indican que el troceado por secciones genera 76 fragmentos (máx. 1.000 caracteres) y el troceado por caracteres genera 44 fragmentos (800 caracteres con solape de 100). El troceado por caracteres ha demostrado cortar tablas y apartados críticos por la mitad, comprometiendo la integridad de la información recuperada.

## Opciones consideradas

| Opción | A favor | En contra | Evidencia |
| :--- | :--- | :--- | :--- |
| **Troceado por secciones** | Mantiene la coherencia semántica de tablas y listas. Evita cortar definiciones de políticas o catálogos. | Puede generar fragmentos muy largos si una sección es extensa, aunque el límite de 1.000 caracteres lo controla. | Los datos muestran que este método no rompe la estructura de los documentos, a diferencia del troceado por caracteres. |
| **Troceado por caracteres (800/100)** | Uniformidad en el tamaño de los embeddings. | Rompe la semántica al cortar tablas y apartados. Dificulta la recuperación de reglas completas (ej. costes o etiquetas obligatorias). | Los datos de prueba confirman que "cortan tablas y apartados por la mitad". |

## Decisión
Se adopta el **troceado por secciones** con un límite máximo de 1.000 caracteres por fragmento.

## Consecuencias
*   **Positivas:** La recuperación de información será más fiable, especialmente para tablas de costes, tipos de instancia y etiquetas obligatorias, que son críticas para la validación de la política ATL-INF-006.
*   **Negativas:** Algunos fragmentos pueden ser ligeramente más largos que los generados por caracteres, lo que podría aumentar marginalmente el coste de tokens en la fase de recuperación, pero mejora la precisión.
*   **Revisión:** Se revisará si el volumen de documentos crece significativamente o si se introducen documentos con secciones extremadamente largas que superen consistentemente el límite de 1.000 caracteres, requiriendo una subdivisión jerárquica.

---

# ADR-002: Distribución de fuentes de conocimiento (RAG vs. Contexto Fijo vs. Herramientas)

**Estado:** Aceptado
**Fecha:** 2026-12-15
**Decisores:** Equipo R2 · InfraPilot

## Contexto
El asistente debe responder a peticiones de entornos, validar contra políticas y generar Terraform. No todas las fuentes de información tienen la misma naturaleza ni frecuencia de cambio. Se debe decidir cómo alimentar al modelo para maximizar la precisión y minimizar la latencia.

## Opciones consideradas

| Opción | A favor | En contra | Evidencia |
| :--- | :--- | :--- | :--- |
| **Todo vía RAG** | Escalable. Permite actualizar documentos sin reentrenar. | El modelo puede "alucinar" si la recuperación es imprecisa. Latencia en cada consulta. | Los datos de prueba (E2-01 a E2-05) muestran que la recuperación RAG es efectiva para políticas y catálogos, pero requiere precisión en el troceado. |
| **Contexto fijo para políticas críticas + RAG para catálogos** | Las políticas (ATL-INF-006) y procedimientos (ATL-OPS-008) son estables y críticas para la seguridad. Incluirlas siempre garantiza cumplimiento. El catálogo (ATL-INF-007) cambia con versiones de módulos, ideal para RAG. | Aumenta el tamaño del prompt base. | La política ATL-INF-006 define reglas de seguridad (etiquetas, regiones, cifrado) que no deben depender de una recuperación exitosa. El catálogo ATL-INF-007 tiene versiones específicas (v2.3.0, v3.1.0) que pueden variar. |
| **Herramientas externas para validación** | Precisión absoluta en validaciones de coste y cumplimiento. | Complejidad de integración. El modelo debe saber cuándo llamar a la herramienta. | La política ATL-INF-006 tiene reglas numéricas estrictas (costes por entorno, tipos de instancia). Una herramienta de validación externa es más fiable que la interpretación del LLM. |

## Decisión
Se implementa una estrategia híbrida:
1.  **Contexto Fijo:** Las políticas ATL-INF-006 (Infraestructura) y ATL-OPS-008 (Cambios) se incluyen siempre en el system prompt o contexto inmediato, dado su carácter normativo y crítico para la seguridad y el cumplimiento.
2.  **RAG:** El catálogo ATL-INF-007 (Módulos Terraform) se recupera vía RAG para acceder a las versiones y costes específicos de los módulos solicitados.
3.  **Herramientas:** Se utilizarán herramientas externas para la validación numérica de costes y la generación de código Terraform, evitando que el LLM realice cálculos o sintaxis desde cero sin verificación.

## Consecuencias
*   **Positivas:** Garantiza que las reglas de seguridad y cumplimiento (etiquetas, regiones, cifrado) se apliquen siempre. Reduce el riesgo de alucinación en datos críticos.
*   **Negativas:** El prompt base es más grande. Requiere mantenimiento de la integración con herramientas externas.
*   **Revisión:** Se revisará si el tamaño del contexto fijo impacta negativamente en la latencia o el coste, o si las políticas cambian con tanta frecuencia que sea mejor moverlas a RAG.

---

# ADR-003: Política de abstención y permisos de documentos

**Estado:** Aceptado
**Fecha:** 2026-12-15
**Decisores:** Equipo R2 · InfraPilot

## Contexto
El asistente debe manejar solicitudes que pueden violar políticas (ej. bucket público, instancias GPU no aprobadas) o carecer de información suficiente. Debe decidir cuándo abstenerse, cuándo pedir datos y cuándo rechazar la solicitud. La política ATL-INF-006 y ATL-OPS-008 establecen límites claros.

## Opciones consideradas

| Opción | A favor | En contra | Evidencia |
| :--- | :--- | :--- | :--- |
| **Abstención total ante ambigüedad** | Evita errores. El usuario debe proporcionar todos los datos. | Experiencia de usuario pobre. El asistente no ayuda a completar la solicitud. | La política ATL-INF-006 requiere datos específicos (centro de coste, responsable). Sin ellos, no se puede validar. |
| **Recogida activa de datos + Rechazo explícito de violaciones** | Mejora la UX al guiar al usuario. Rechaza claramente lo que viola la política (ej. bucket público). | Requiere lógica compleja para distinguir entre "falta de datos" y "violación de política". | Los datos de prueba (E2-02) muestran una solicitud de bucket público, que está prohibida. La E2-01 muestra una solicitud válida pero incompleta (falta responsable). |
| **Permisos por documento** | Control granular sobre qué información puede usar el asistente. | Complejidad de gestión de permisos. | Todos los documentos son "Interno" y están disponibles para el equipo de Plataforma. No hay necesidad de restringir el acceso a los documentos base. |

## Decisión
Se implementa una política de **recogida activa de datos y rechazo explícito de violaciones**:
1.  **Falta de datos:** Si faltan datos obligatorios (ej. `centro_coste`, `responsable`), el asistente debe preguntar por ellos antes de proceder. No debe asumir valores.
2.  **Violación de política:** Si la solicitud viola una política clara (ej. bucket público, instancia GPU sin aprobación, región fuera de UE), el asistente debe **rechazar la solicitud** inmediatamente, citando la norma violada (ej. "Está prohibido cualquier bucket con acceso público según ATL-INF-006 §7").
3.  **Permisos:** Todos los documentos facilitados (ATL-INF-006, ATL-INF-007, ATL-OPS-008) están disponibles para el asistente sin restricciones adicionales, ya que son de clasificación "Interno" y necesarios para la operación.

## Consecuencias
*   **Positivas:** Mejora la experiencia de usuario al guiar la solicitud. Garantiza el cumplimiento estricto de la política al rechazar violaciones claras. Evita la generación de código o propuestas no conformes.
*   **Negativas:** El asistente puede parecer "rígido" si no puede interpretar solicitudes ambiguas que podrían ser válidas con ajustes.
*   **Revisión:** Se revisará si la tasa de rechazos por violaciones es demasiado alta, lo que podría indicar que la política es demasiado restrictiva o que el asistente no está interpretando correctamente las excepciones (ej. emergencias).