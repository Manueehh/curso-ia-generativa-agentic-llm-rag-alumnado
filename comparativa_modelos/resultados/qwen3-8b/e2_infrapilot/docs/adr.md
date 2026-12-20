**ADR-001**  
**Estado:** Aprobado  
**Fecha:** 2026-12-15  
**Decisores:** Plataforma e infraestructura, Equipo de IA generativa  
**Contexto:**  
El equipo de IA generativa necesita un mecanismo de troceado para manejar documentos grandes y fragmentarlos en trozos manejables para el modelo. El objetivo es optimizar la eficiencia del proceso de recuperación de información y garantizar que los datos se procesen correctamente.  

**Opciones consideradas:**  
| Opción | A favor | En contra | Evidencia |
| --- | --- | --- | --- |
| Troceado por secciones (máximo de unos 1.000 caracteres) | ✅ Permite mantener la coherencia de los contenidos y facilita la recuperación de información específica | ❌ Puede fragmentar tablas y apartados por la mitad | ✅ Se han identificado 76 trozos por secciones en los documentos |
| Troceado por caracteres (800 con solape de 100) | ✅ Facilita la recuperación de información en contextos donde los trozos son muy largos | ❌ Puede generar redundancia y dificultar la identificación de información específica | ✅ Se han identificado 44 trozos por caracteres en los documentos |

**Decisión:**  
Se adopta el troceado por secciones (máximo de unos 1.000 caracteres).  

**Consecuencias:**  
- **Positivas:** Mantenimiento de la coherencia de los contenidos y facilita la recuperación de información específica.  
- **Negativas:** Posible fragmentación de tablas y apartados por la mitad.  
- **Revisión:** Si se detecta que el troceado por secciones no es suficiente para mantener la coherencia de los contenidos, se revisará la opción de troceado por caracteres.

---

**ADR-002**  
**Estado:** Aprobado  
**Fecha:** 2026-12-15  
**Decisores:** Plataforma e infraestructura, Equipo de IA generativa  
**Contexto:**  
El equipo de IA generativa necesita definir qué fuentes van por RAG, contexto fijo o herramienta. El objetivo es garantizar que la información recuperada sea precisa y relevante.  

**Opciones consideradas:**  
| Opción | A favor | En contra | Evidencia |
| --- | --- | --- | --- |
| Fuentes por RAG | ✅ Permite recuperar información específica y contextualizada | ❌ Puede generar información no precisa si no se maneja correctamente | ✅ Se han identificado 12 documentos que pueden ser utilizados por RAG |
| Fuentes por contexto fijo | ✅ Facilita la recuperación de información en contextos donde los trozos son muy largos | ❌ Puede generar redundancia y dificultar la identificación de información específica | ✅ Se han identificado 12 documentos que pueden ser utilizados por contexto fijo |

**Decisión:**  
Se adopta el uso de fuentes por RAG.  

**Consecuencias:**  
- **Positivas:** Permite recuperar información específica y contextualizada.  
- **Negativas:** Posible generación de información no precisa si no se maneja correctamente.  
- **Revisión:** Si se detecta que el uso de fuentes por RAG no es suficiente para garantizar la precisión de la información recuperada, se revisará la opción de fuentes por contexto fijo.

---

**ADR-003**  
**Estado:** Aprobado  
**Fecha:** 2026-12-15  
**Decisores:** Plataforma e infraestructura, Equipo de IA generativa  
**Contexto:**  
El equipo de IA generativa necesita definir la política de abstención o permisos de los documentos. El objetivo es garantizar que la información recuperada sea precisa y relevante.  

**Opciones consideradas:**  
| Opción | A favor | En contra | Evidencia |
| --- | --- | --- | --- |
| Abstención de documentos | ✅ Permite evitar la recuperación de información no precisa | ❌ Puede generar información no relevante | ✅ Se han identificado 12 documentos que pueden ser utilizados por RAG |
| Permiso de documentos | ✅ Facilita la recuperación de información en contextos donde los trozos son muy largos | ❌ Puede generar redundancia y dificultar la identificación de información específica | ✅ Se han identificado 12 documentos que pueden ser utilizados por contexto fijo |

**Decisión:**  
Se adopta la política de permiso de documentos.  

**Consecuencias:**  
- **Positivas:** Facilita la recuperación de información en contextos donde los trozos son muy largos.  
- **Negativas:** Posible generación de redundancia y dificultad para identificar información específica.  
- **Revisión:** Si se detecta que la política de permiso de documentos no es suficiente para garantizar la relevancia de la información recuperada, se revisará la opción de abstención de documentos.