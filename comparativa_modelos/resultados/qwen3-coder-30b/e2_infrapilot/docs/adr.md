**ADR-001: Estrategia de troceado**

- **Estado:** Aprobado
- **Fecha:** 2026-12-15
- **Decisores:** Equipo R2 · InfraPilot
- **Contexto:** Para el funcionamiento del agente de IA, se requiere una estrategia de troceado de documentos que equilibre la precisión de la recuperación con la complejidad computacional. Se evaluaron dos enfoques: troceado por secciones y troceado por caracteres.
- **Opciones consideradas:**

| Opción | A favor | En contra | Evidencia |
| --- | --- | --- | --- |
| Troceado por secciones | Mantiene la coherencia de los contenidos, evita cortes de tablas o apartados. Facilita la interpretación del contexto. | Puede resultar en fragmentos muy largos o cortes inapropiados si las secciones son muy grandes o muy pequeñas. | Los documentos tienen una estructura clara con títulos y secciones bien definidas. |
| Troceado por caracteres | Más granular, permite recuperar información específica. | Puede cortar tablas o frases, dificultando la comprensión del contexto. | El tamaño promedio de los trozos es de 800 caracteres con solape de 100, lo que puede provocar fragmentos incompletos. |

- **Decisión:** Se adopta el troceado por secciones como estrategia principal, con un límite de 1.000 caracteres por trozo, evitando cortes de tablas o apartados. Se permite un solape de 100 caracteres entre trozos para mantener la continuidad del contenido.
- **Consecuencias:**
  - **Positivas:** Mejora la calidad de la recuperación de información, facilita la comprensión del contexto por parte del agente.
  - **Negativas:** Puede generar trozos muy largos o muy cortos, dependiendo de la estructura de los documentos.
  - **Revisión:** Se revisará si se observan problemas de precisión en la recuperación o en la interpretación del contexto durante el uso en producción.

---

**ADR-002: Fuentes para RAG, contexto fijo o herramienta**

- **Estado:** Aprobado
- **Fecha:** 2026-12-15
- **Decisores:** Equipo R2 · InfraPilot
- **Contexto:** Se requiere definir si los documentos se incluyen como contexto fijo o se recuperan mediante una herramienta de RAG. La decisión afecta a la forma en que se procesa la información para la generación de respuestas.
- **Opciones consideradas:**

| Opción | A favor | En contra | Evidencia |
| --- | --- | --- | --- |
| Contexto fijo | Simplifica la implementación del agente. No requiere integración con una herramienta externa. | Limita la capacidad de adaptación a nuevos documentos o cambios en la política. | La cantidad de documentos es estable y conocida. |
| Herramienta de RAG | Permite una recuperación dinámica de información, adaptándose a nuevos documentos o cambios. | Requiere integración compleja con una base de datos vectorial o similar. | La infraestructura ya dispone de capacidades de búsqueda vectorial. |

- **Decisión:** Se utiliza una herramienta de RAG para la recuperación de documentos, con un mecanismo de actualización automática de la base de conocimiento basada en los documentos definidos en el repositorio.
- **Consecuencias:**
  - **Positivas:** Mayor flexibilidad para incorporar nuevos documentos o cambios en la política. Mejora la precisión de las respuestas.
  - **Negativas:** Aumenta la complejidad técnica del sistema. Requiere mantenimiento de la base de datos vectorial.
  - **Revisión:** Se revisará la eficiencia del sistema de RAG en producción, especialmente en cuanto a tiempos de respuesta y precisión de la recuperación.

---

**ADR-003: Política de abstención o permisos de documentos**

- **Estado:** Aprobado
- **Fecha:** 2026-12-15
- **Decisores:** Equipo R2 · InfraPilot
- **Contexto:** Se requiere establecer una política clara sobre qué documentos pueden ser consultados por el agente de IA y cuáles están restringidos. Esto asegura la protección de información sensible y el cumplimiento de las normativas internas.
- **Opciones consideradas:**

| Opción | A favor | En contra | Evidencia |
| --- | --- | --- | --- |
| Todos los documentos son consultables | Facilita la generación de respuestas completas y precisas. | Puede exponer información sensible o no autorizada. | Algunos documentos contienen información de acceso restringido. |
| Solo documentos con permiso explícito son consultables | Asegura la protección de información sensible. Reduce riesgos de filtración. | Puede limitar la capacidad del agente para responder preguntas sobre ciertos temas. | Se ha definido una clasificación de documentos (Interno, Confidencial, Público) y se aplican permisos según el nivel. |

- **Decisión:** Solo se permiten la consulta y el uso de documentos clasificados como "Interno" o "Público". Los documentos de nivel "Confidencial" o "Restringido" están excluidos del RAG.
- **Consecuencias:**
  - **Positivas:** Protección de información sensible. Cumplimiento de normativas internas.
  - **Negativas:** Puede haber casos en los que el agente no pueda proporcionar respuestas completas si la información está en documentos restringidos.
  - **Revisión:** Se revisará la política de permisos si se detectan casos de uso frecuentes que requieran acceso a documentos restringidos.