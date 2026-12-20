**ADR-001 · Estrategia de troceado**

**Estado:** Aprobado  
**Fecha:** 2026-12-15  
**Decisores:** Equipo R3 · PMO Copilot  
**Contexto:** El material proporcionado incluye múltiples documentos con contenido extenso, que requieren un procesamiento eficiente para extraer información relevante. El troceado se ha identificado como una herramienta necesaria para optimizar la recuperación de datos.  
**Opciones consideradas:**  
| Opción | A favor | En contra | Evidencia |
| --- | --- | --- | --- |
| Troceado por secciones (máximo 1.000 caracteres) | Permite mantener el contexto de cada sección | Puede fragmentar tablas y apartados | Se necesita mantener la coherencia de los datos |
| Troceado por caracteres (800 con solape de 100) | Facilita la recuperación de información específica | Puede omitir información relevante | Es más eficiente para consultas puntuales |

**Decisión:** Aprobar el troceado por secciones (máximo 1.000 caracteres) para mantener el contexto de cada sección, aunque se acepta que puede fragmentar tablas y apartados.  
**Consecuencias:**  
- **Positivas:** Mejora la legibilidad y el contexto de los trozos.  
- **Negativas:** Posible fragmentación de tablas y apartados.  
- **Revisión:** Si se detecta que el troceado por secciones no es suficiente para ciertos tipos de datos, se considerará el troceado por caracteres.

---

**ADR-002 · Fuentes que van por RAG, contexto fijo o herramienta**

**Estado:** Aprobado  
**Fecha:** 2026-12-15  
**Decisores:** Equipo R3 · PMO Copilot  
**Contexto:** Se debe definir qué fuentes se procesarán mediante RAG, contexto fijo o herramienta para garantizar la precisión y la eficiencia del procesamiento.  
**Opciones consideradas:**  
| Opción | A favor | En contra | Evidencia |
| --- | --- | --- | --- |
| Usar RAG para documentos con contenido estructurado | Permite recuperar información específica | Puede generar errores en datos no estructurados | Se requiere un modelo de lenguaje de alta precisión |
| Usar contexto fijo para documentos con tablas y listas | Facilita la recuperación de datos tabulares | Puede omitir información no tabular | Es más eficiente para consultas específicas |

**Decisión:** Usar RAG para documentos con contenido estructurado y contexto fijo para documentos con tablas y listas.  
**Consecuencias:**  
- **Positivas:** Mejora la precisión en la recuperación de datos estructurados y tabulares.  
- **Negativas:** Posible error en la interpretación de datos no estructurados.  
- **Revisión:** Si se detecta que el contexto fijo no es suficiente para ciertos tipos de datos, se considerará el uso de RAG para todos los documentos.

---

**ADR-003 · Política de abstención o permisos de los documentos**

**Estado:** Aprobado  
**Fecha:** 2026-12-15  
**Decisores:** Equipo R3 · PMO Copilot  
**Contexto:** Se debe definir la política de abstención o permisos de los documentos para garantizar la seguridad y la privacidad de la información.  
**Opciones consideradas:**  
| Opción | A favor | En contra | Evidencia |
| --- | --- | --- | --- |
| Abstenerse de procesar documentos clasificados como "Interno" | Protege la información sensible | Puede limitar la disponibilidad de datos | Se requiere cumplimiento de normas de seguridad |
| Usar permisos de lectura para documentos internos | Permite el acceso controlado | Puede generar riesgos de exposición | Se requiere un sistema de gestión de permisos robusto |

**Decisión:** Abstenerse de procesar documentos clasificados como "Interno" para proteger la información sensible.  
**Consecuencias:**  
- **Positivas:** Protección de la información sensible y cumplimiento de normas de seguridad.  
- **Negativas:** Limitación de la disponibilidad de datos internos.  
- **Revisión:** Si se detecta que la abstención limita la disponibilidad de datos necesarios, se considerará el uso de permisos de lectura con un sistema de gestión de permisos robusto.