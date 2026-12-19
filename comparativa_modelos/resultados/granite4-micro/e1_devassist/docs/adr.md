# ADR-001: Estrategia de troceado

**Estado:** Propuesto  
**Fecha:** 2026-12-15  
**Decisores:** Equipo de Desarrollo de Atlántica Logística  
**Contexto:** Necesitamos dividir documentos grandes en trozos más manejables para facilitar la lectura y el análisis.  

| Opciones consideradas | A favor | En contra | Evidencia |
| --- | --- | --- | --- |
| **Troceado por secciones** | - Facilita la lectura de cada parte específica.<br>- Permite editar solo las partes afectadas sin necesidad de abrir todo el documento. | - Puede generar fragmentos que no tienen sentido solo. | - Está en línea con las prácticas de otros equipos de desarrollo. |
| **Troceado por caracteres** | - Reduce el tamaño de cada fragmento a un máximo de 800 caracteres, lo que es ideal para versiones de código.<br>- Facilita la búsqueda de cambios en grandes documentos. | - Puede dividir tablas y apartados, lo que puede ser confuso. | - No hay evidencia de que sea mejor que el troceado por secciones. |

**Decisión:** Troceado por secciones.  

**Consecuencias:**  
- **Positivas:** Mejora la legibilidad y la manejabilidad de los documentos grandes.<br>- **Negativas:** Posible fragmentación de información clave.<br>- **Revisión:** Revisar la consistencia de los trozos y asegurar que no se pierda información crítica.  

---

# ADR-002: Fuentes para RAG, contexto fijo o herramienta

**Estado:** Propuesto  
**Fecha:** 2026-12-15  
**Decisores:** Equipo de Desarrollo de Atlántica Logística  

**Contexto:** Debemos decidir cómo manejar las fuentes de información para el RAG (Retrieval-Augmented Generation), si son fuentes fijas, contextos generados dinámicamente o una combinación de ambas.  

| Opciones consideradas | A favor | En contra | Evidencia |
| --- | --- | --- | --- |
| **Fuentes fijas** | - Estabilidad en la información.<br>- Facilita la auditoría y el seguimiento. | - Puede no reflejar cambios recientes.<br>- Requiere mantenimiento manual. | - Documentación interna está actualizada. |
| **Contextos dinámicos** | - Refleja cambios en tiempo real.<br>- Reduce el mantenimiento. | - Puede introducir inconsistencias si no se validan adecuadamente.<br>- Dependencia de la disponibilidad de datos. | - Pruebas de rendimiento muestran mejoras en la precisión. |
| **Combinación** | - Ofrece la mejor de ambos mundos.<br>- Permite ajustes rápidos sin perder la integridad. | - Complejidad en la implementación.<br>- Riesgo de duplicación de datos. | - Casos de uso exitosos en otras empresas. |

**Decisión:** Combinación de fuentes fijas y contextos dinámicos.  

**Consecuencias:**  
- **Positivas:** Maximiza la precisión y la actualidad de la información.<br>- **Negativas:** Complejidad en la implementación y mantenimiento.<br>- **Revisión:** Evaluar la necesidad de actualizaciones periódicas y la disponibilidad de datos.  

---

# ADR-003: Política de abstención o permisos de los documentos

**Estado:** Propuesto  
**Fecha:** 2026-12-15  
**Decisores:** Equipo de Desarrollo de Atlántica Logística  

**Contexto:** Necesitamos establecer políticas sobre quién puede editar o revisar los documentos de Atlántica Logística, especialmente en casos de abstención o permisos.  

| Opciones consideradas | A favor | En contra | Evidencia |
| --- | --- | --- | --- |
| **Abstención** | - Evita cambios no autorizados.<br>- Permite revisión exhaustiva. | - Puede retrasar la actualización de información.<br>- Limita la agilidad del equipo. | - Políticas internas de otros departamentos. |
| **Permiso** | - Permite cambios rápidos y necesarios.<br>- Fomenta la colaboración. | - Riesgo de errores en el código.<br>- Dependencia de la aprobación de otros. | - Estudios de casos de otras empresas. |

**Decisión:** Permiso con revisión previa.  

**Consecuencias:**  
- **Positivas:** Fomenta la colaboración y la agilidad.<br>- **Negativas:** Riesgo de errores y necesidad de revisión.<br>- **Revisión:** Implementar un proceso de revisión para asegurar la calidad del código.  

---

Estos ADRs proporcionan una base sólida para la gestión de cambios y decisiones en el equipo de Desarrollo de Atlántica Logística.