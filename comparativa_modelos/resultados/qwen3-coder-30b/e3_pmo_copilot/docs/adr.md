**ADR-001: Estrategia de troceado**

**Estado:** Aprobado  
**Fecha:** 2026-12-15  
**Decisores:** Equipo R3 · PMO Copilot  

**Contexto:**  
Para el funcionamiento eficiente del sistema de RAG, se requiere una estrategia de troceado que equilibre la precisión de la recuperación con la complejidad computacional. Se evaluaron dos enfoques: troceado por secciones y troceado por caracteres con solape.

**Opciones consideradas:**

| Opción | A favor | En contra | Evidencia |
| --- | --- | --- | --- |
| Troceado por secciones | Mantiene la coherencia temática de los contenidos. Facilita la identificación de fuentes relevantes. | Puede omitir información contextual clave si una sección es corta o incompleta. | 12 documentos dan 76 trozos por secciones, con un tamaño promedio de 641 tokens (máximo 1.000 caracteres). |
| Troceado por caracteres con solape | Permite recuperar información más precisa, incluso si está dividida por líneas o tablas. | Aumenta el número de trozos (44 en total), lo que incrementa el costo computacional. | 44 trozos con 800 caracteres y solape de 100 caracteres. |

**Decisión:**  
Se adopta el troceado por secciones como estrategia principal, con un límite de 1.000 caracteres por trozo, para mantener la coherencia temática y evitar fragmentación excesiva de contenido.

**Consecuencias:**  
- **Positivas:** Mejor rendimiento en la recuperación de contexto, menor complejidad en el procesamiento.  
- **Negativas:** Posible pérdida de precisión en fragmentos cortos o intermedios.  
- **Revisión:** Evaluar en futuras iteraciones si se requiere mayor precisión en ciertos tipos de contenido.

---

**ADR-002: Fuentes para RAG, contexto fijo o herramienta**

**Estado:** Aprobado  
**Fecha:** 2026-12-15  
**Decisores:** Equipo R3 · PMO Copilot  

**Contexto:**  
Se requiere definir cómo se gestionan las fuentes de información en el sistema RAG: si se usan como contexto fijo, como herramientas o una combinación de ambas. Esto afecta la precisión de las respuestas y la capacidad de actualización.

**Opciones consideradas:**

| Opción | A favor | En contra | Evidencia |
| --- | --- | --- | --- |
| Contexto fijo | Simplifica el flujo de datos y reduce latencia. Facilita la replicabilidad de resultados. | No permite actualizaciones dinámicas. | Los documentos de metodología y actas son estáticos y se usan como base para respuestas. |
| Uso como herramienta | Permite integrar actualizaciones en tiempo real. Soporta interacción con fuentes externas. | Aumenta la complejidad del sistema y el riesgo de errores. | Se requiere acceso a datos como el backlog o actas actualizadas, que pueden cambiar con frecuencia. |

**Decisión:**  
Se utiliza una combinación: los documentos de metodología y actas se mantienen como contexto fijo, mientras que los datos dinámicos (como el backlog o actas recientes) se acceden como herramientas.

**Consecuencias:**  
- **Positivas:** Equilibrio entre estabilidad y actualización. Mejora la precisión de las respuestas.  
- **Negativas:** Mayor complejidad en la gestión de fuentes.  
- **Revisión:** Evaluar la necesidad de automatizar la actualización de fuentes fijas si se requiere.

---

**ADR-003: Política de abstención o permisos de documentos**

**Estado:** Aprobado  
**Fecha:** 2026-12-15  
**Decisores:** Equipo R3 · PMO Copilot  

**Contexto:**  
Se requiere establecer una política clara sobre qué documentos pueden ser usados en el RAG y cuáles deben ser excluidos, para garantizar la seguridad, privacidad y calidad de las respuestas.

**Opciones consideradas:**

| Opción | A favor | En contra | Evidencia |
| --- | --- | --- | --- |
| Uso exclusivo de documentos clasificados como "Internos" o "Confidenciales" | Asegura que solo se utilicen documentos autorizados. Reduce riesgos de divulgación. | Puede limitar la capacidad de respuesta si se requiere información de fuentes externas. | El documento 09_metodologia_proyectos.md es de clasificación "Interno", y se usa como base. |
| Uso de todos los documentos con permisos de acceso | Permite una cobertura más amplia de información. Facilita el acceso a datos relevantes. | Aumenta el riesgo de incluir información sensible o no actualizada. | Algunos documentos como actas o informes pueden contener datos sensibles o ser temporales. |

**Decisión:**  
Solo se permiten documentos con clasificación "Interno" o "Confidencial" para ser usados en el RAG, y se excluyen aquellos con clasificación "Público" o "Restringido", salvo que se autorice explícitamente.

**Consecuencias:**  
- **Positivas:** Mejora la seguridad y privacidad de los datos. Reduce riesgos de divulgación.  
- **Negativas:** Puede limitar la capacidad de respuesta si se requiere información de fuentes no clasificadas.  
- **Revisión:** Evaluar si se puede ampliar la política a documentos de acceso restringido pero no confidenciales.