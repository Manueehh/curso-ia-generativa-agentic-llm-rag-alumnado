# ADR-001: Estrategia de troceado de documentos para RAG

**Estado:** Propuesto
**Fecha:** 2026-12-15
**Decisores:** Oficina de Arquitectura, Equipo R1 DevAssist

## Contexto
Se requiere indexar el conocimiento corporativo (guías de estilo, arquitectura, procedimientos) en un sistema RAG. Los datos de prueba muestran que el troceado por caracteres (800 con solape) corta tablas y apartados por la mitad, degradando la calidad de la recuperación. El troceado por secciones semánticas mantiene la integridad de la información.

## Opciones consideradas

| Opción | A favor | En contra | Evidencia |
| :--- | :--- | :--- | :--- |
| **Troceado por secciones semánticas** | Mantiene la coherencia lógica de los apartados (ej. "4. Importes y cálculos monetarios"). Evita cortar tablas o listas. | Requiere un parser que entienda la estructura Markdown (encabezados). | Los datos muestran 76 trozos por secciones vs 44 por caracteres, con mejor preservación del contexto. |
| **Troceado por caracteres con solape** | Implementación trivial. | Corta tablas y apartados por la mitad, perdiendo contexto estructural. | Los datos indican que esta opción "corta tablas y apartados por la mitad". |

## Decisión
Se adopta el **troceado por secciones semánticas**. Se definirá una sección como el bloque de texto comprendido entre dos encabezados de nivel 2 (`##`) o superior, manteniendo el encabezado como parte del trozo para preservar el contexto.

## Consecuencias
*   **Positivas:** Mayor precisión en la recuperación de información específica (ej. reglas de estilo en apartados concretos).
*   **Negativas:** Mayor complejidad inicial en la construcción del pipeline de indexación.
*   **Revisión:** Se revisará si los trozos resultantes superan el límite de tokens del modelo de lenguaje en producción.

***

# ADR-002: Asignación de fuentes a estrategias de recuperación

**Estado:** Propuesto
**Fecha:** 2026-12-15
**Decisores:** Oficina de Arquitectura, Equipo R1 DevAssist

## Contexto
No todos los documentos tienen la misma naturaleza ni frecuencia de cambio. Asignar una única estrategia de recuperación (RAG) a todos los datos puede ser ineficiente o impreciso. Se debe definir qué fuentes van por RAG, qué van en contexto fijo (system prompt) y cuáles se acceden vía herramienta.

## Opciones consideradas

| Opción | A favor | En contra | Evidencia |
| :--- | :--- | :--- | :--- |
| **RAG para todo** | Simplifica la arquitectura. | El contexto del sistema se satura con información estática (ej. estructura de directorios). | La guía de estilo y la arquitectura son documentos de referencia rápida, no de consulta compleja. |
| **Híbrido (RAG + Contexto Fijo + Herramientas)** | Optimiza el uso de tokens y la precisión. La guía de estilo y la arquitectura son estáticas y cortas, ideales para contexto fijo. Los procedimientos de cambio requieren consulta precisa de tablas, ideal para RAG o herramientas. | Mayor complejidad en la orquestación del agente. | Los documentos 04 y 05 son cortos (~765 y ~581 tokens) y contienen reglas estrictas. El documento 08 contiene tablas de fechas y aprobaciones. |

## Decisión
*   **Contexto Fijo:** `04_guia_estilo_python.md` y `05_arquitectura_referencia.md`. Son documentos de referencia rápida, de tamaño reducido y contenido estable. Se inyectarán en el prompt del sistema.
*   **RAG:** `08_procedimiento_gestion_cambios.md` y cualquier otro documento largo o dinámico. Requiere búsqueda semántica para encontrar ventanas de cambio o tipos específicos.
*   **Herramientas:** Lectura de ficheros de código fuente (`codigo/tarifas/...`) y ejecución de pruebas. No se indexan en RAG, se acceden bajo demanda mediante herramientas.

## Consecuencias
*   **Positivas:** Reducción de latencia y coste de tokens para consultas frecuentes sobre estilo y arquitectura. Mayor precisión para procedimientos complejos.
*   **Negativas:** Riesgo de desactualización si el contexto fijo no se actualiza al desplegar cambios en las guías.
*   **Revisión:** Se revisará si la guía de estilo crece más allá de 2000 tokens, momento en el que podría migrarse a RAG.

***

# ADR-003: Política de abstención y permisos de documentos

**Estado:** Propuesto
**Fecha:** 2026-12-15
**Decisores:** Oficina de Arquitectura, Equipo R1 DevAssist

## Contexto
Los documentos corporativos tienen diferentes niveles de clasificación (Interno, Confidencial, Público). El asistente de IA debe saber cuándo responder y cuándo abstenerse, así como qué permisos tienen los usuarios para acceder a la información.

## Opciones consideradas

| Opción | A favor | En contra | Evidencia |
| :--- | :--- | :--- | :--- |
| **Abstención por clasificación** | Cumple con las políticas de seguridad de la información. Evita fugas de información sensible. | Puede frustrar al usuario si no se explica claramente por qué no se responde. | Todos los documentos proporcionados tienen clasificación "Interno". No hay datos públicos ni confidenciales explícitos en el material. |
| **Permisos basados en rol** | Permite acceso granular. | Complejo de implementar y mantener. Requiere integración con el sistema de identidad. | No se dispone de información sobre roles de usuario en el material facilitado. |

## Decisión
Se establece una política de **Abstención por Clasificación**. Dado que todos los documentos de referencia proporcionados están clasificados como "Interno", el asistente responderá a cualquier usuario autenticado en el entorno de desarrollo. Si se detectan documentos clasificados como "Confidencial" o "Restringido", el asistente se abstendrá de responder y notificará al usuario que la información no está disponible para su nivel de acceso. No se implementarán permisos basados en rol hasta que se disponga de una integración con el sistema de identidad corporativo.

## Consecuencias
*   **Positivas:** Cumplimiento básico de seguridad sin complejidad adicional.
*   **Negativas:** Posible frustración de usuarios con acceso legítimo si la clasificación no está bien etiquetada.
*   **Revisión:** Se revisará la política cuando se integre el sistema de autenticación de usuarios de Atlántica Logística.