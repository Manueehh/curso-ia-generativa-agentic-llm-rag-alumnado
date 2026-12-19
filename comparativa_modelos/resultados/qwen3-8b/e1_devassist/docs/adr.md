**ADR-001: Estrategia de troceado**

- **Estado**: Aceptado  
- **Fecha**: 2026-12-15  
- **Decisores**: Oficina de Arquitectura, Equipo de IA Generativa  
- **Contexto**: Los documentos del repositorio se han dividido en trozos para facilitar el procesamiento por modelos de lenguaje. Sin embargo, el troceado actual genera fragmentos incompletos y corta tablas y apartados.  
- **Opciones consideradas**:  
  | Opción | A favor | En contra | Evidencia |  
  |--------|--------|----------|----------|  
  | Troceado por secciones (máximo 1.000 caracteres) | ✅ Facilita la comprensión de contenido específico | ❌ Corta tablas y apartados | Documentos con tablas y secciones largas |  
  | Troceado por caracteres (800 con solape de 100) | ✅ Mantiene coherencia de párrafos | ❌ Genera fragmentos incompletos | Documentos con párrafos continuos |  
- **Decisión**: Adoptar el troceado por secciones (máximo 1.000 caracteres) para facilitar la comprensión de contenido específico, manteniendo la coherencia de secciones y tablas.  
- **Consecuencias**:  
  - **Positivas**: Mejora la precisión en la recuperación de información específica.  
  - **Negativas**: Posible fragmentación de tablas y secciones.  
  - **Revisión**: Si se detecta que el troceado por secciones afecta la recuperación de información crítica, se evaluará el troceado por caracteres.

**ADR-002: Qué fuentes van por RAG, contexto fijo o herramienta**

- **Estado**: Aceptado  
- **Fecha**: 2026-12-15  
- **Decisores**: Oficina de Arquitectura, Equipo de IA Generativa  
- **Contexto**: Los servicios que usan modelos de lenguaje acceden a la base vectorial corporativa (PostgreSQL con pgvector) para recuperación aumentada (RAG). Se debe definir qué fuentes se usan en cada contexto.  
- **Opciones consideradas**:  
  | Opción | A favor | En contra | Evidencia |  
  |--------|--------|----------|----------|  
  | Fuentes fijas para cada consulta | ✅ Facilita la consistencia de resultados | ❌ Limita la flexibilidad | Consultas con contexto específico |  
  | Uso de herramientas para seleccionar fuentes | ✅ Mayor flexibilidad y precisión | ❌ Mayor complejidad | Consultas dinámicas y contextuales |  
- **Decisión**: Usar herramientas para seleccionar fuentes en cada consulta, permitiendo una mayor flexibilidad y precisión en la recuperación.  
- **Consecuencias**:  
  - **Positivas**: Mejora la adaptabilidad a consultas dinámicas y contextuales.  
  - **Negativas**: Aumenta la complejidad del sistema.  
  - **Revisión**: Si la complejidad del sistema se vuelve inmanejable, se evaluará el uso de fuentes fijas.

**ADR-003: Política de abstención o permisos de los documentos**

- **Estado**: Aceptado  
- **Fecha**: 2026-12-15  
- **Decisores**: Oficina de Arquitectura, Equipo de IA Generativa  
- **Contexto**: Los documentos del repositorio contienen información interna y sensible. Se debe definir una política de permisos para su uso por modelos de lenguaje.  
- **Opciones consideradas**:  
  | Opción | A favor | En contra | Evidencia |  
  |--------|--------|----------|----------|  
  | Abstenerse de usar documentos sensibles | ✅ Protege datos sensibles | ❌ Limita la utilidad de los modelos | Documentos con datos personales y secretos |  
  | Usar documentos con permisos específicos | ✅ Equilibrio entre utilidad y seguridad | ❌ Requiere gestión de permisos | Documentos con etiquetas de acceso |  
- **Decisión**: Usar documentos con permisos específicos, etiquetados según su nivel de acceso.  
- **Consecuencias**:  
  - **Positivas**: Equilibrio entre utilidad y seguridad.  
  - **Negativas**: Requiere gestión adicional de permisos.  
  - **Revisión**: Si la gestión de permisos se vuelve inmanejable, se evaluará la abstención de usar documentos sensibles.