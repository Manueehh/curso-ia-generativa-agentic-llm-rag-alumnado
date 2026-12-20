# ADR-001: Estrategia de troceado

**Estado:** Finalizado  
**Fecha:** 2026-12-15  
**Decisión:** Se utilizará una estrategia de troceado que maximice la consistencia y la relevancia de los fragmentos generados, cortando tablas y apartados por la mitad cuando sea necesario.

**Contexto:**  
Se están trabajando 12 documentos que abarcan diversas políticas y procedimientos de Atlántica Logística. Para facilitar el análisis y la comprensión de estos documentos, se ha decidido trocearlos en fragmentos más pequeños.

**Opciones consideradas:**

| Opción | A favor | En contra | Evidencia |
| --- | --- | --- | --- |
| **Troceado completo** | Maximiza la relevancia de cada fragmento | Puede generar fragmentos muy pequeños y poco útiles | - |
| **Troceado por secciones** | Facilita la lectura y el análisis de cada sección | Puede generar fragmentos demasiado grandes | - |

**Decisión:**  
Se optó por la estrategia de troceado por secciones, ya que permite una mejor organización y comprensión de los documentos.

**Consecuencias:**  
- Positivas: Mejora la legibilidad y la comprensión de los documentos. Facilita la identificación de información específica.
- Negativas: Puede generar algunos fragmentos muy pequeños o demasiado grandes.
- Revisión: Se revisará periódicamente la estrategia de troceado para asegurar que sigue siendo efectiva y relevante.

---

# ADR-002: Fuentes para RAG, contexto fijo o herramienta

**Estado:** Finalizado  
**Fecha:** 2026-12-15  
**Decisión:** Se utilizará una combinación de fuentes para el RAG: fuentes fijas (documentos de política y procedimiento) y herramientas (como el catálogo de módulos de Terraform).

**Contexto:**  
Se necesita una estrategia para integrar fuentes de datos en un sistema de RAG (Retorno Automático de Información), considerando la necesidad de fuentes fijas y herramientas.

**Opciones consideradas:**

| Opción | A favor | En contra | Evidencia |
| --- | --- | --- | --- |
| **Fuentes fijas** | Proporcionan datos confiables y consistentes | Pueden ser limitados en términos de actualización | - |
| **Herramientas** | Permiten la integración de datos dinámicos y actualizados | Pueden ser complejas de implementar | - |

**Decisión:**  
Se optó por una combinación de fuentes fijas y herramientas, lo que permite una integración más robusta y actualizada de los datos.

**Consecuencias:**  
- Positivas: Mejora la precisión y relevancia de la información devuelta por el RAG. Facilita la actualización de los datos.
- Negativas: Puede requerir más recursos para la implementación y mantenimiento de las herramientas.
- Revisión: Se revisará periódicamente la integración de fuentes y herramientas para asegurar que sigan siendo efectivas y relevantes.

---

# ADR-003: Política de abstención o permisos de los documentos

**Estado:** Finalizado  
**Fecha:** 2026-12-15  
**Decisión:** Se establecerá una política de abstención para aquellos que no estén directamente involucrados en el desarrollo o revisión de los documentos, y se otorgarán permisos de acceso a los demás.

**Contexto:**  
Se necesitan establecer políticas de permisos y abstención para garantizar la integridad y la seguridad de los documentos.

**Opciones consideradas:**

| Opción | A favor | En contra | Evidencia |
| --- | --- | --- | --- |
| **Política de abstención** | Evita la duplicación de esfuerzos y garantiza la calidad | Puede limitar la participación de otros | - |
| **Permiso de acceso** | Permite la colaboración y la revisión de documentos | Puede aumentar el riesgo de acceso no autorizado | - |

**Decisión:**  
Se estableció una política de abstención para aquellos que no estén directamente involucrados en el desarrollo o revisión de los documentos, y se otorgarán permisos de acceso a los demás.

**Consecuencias:**  
- Positivas: Mejora la calidad y la eficiencia del trabajo. Reduce la duplicación de esfuerzos.
- Negativas: Puede limitar la participación de otros en el proceso de revisión.
- Revisión: Se revisará periódicamente la política de abstención y permisos para asegurar que sigan siendo efectivas y relevantes.