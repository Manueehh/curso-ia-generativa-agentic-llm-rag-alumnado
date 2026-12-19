### ADR-001: Estrategia de troceado para documentos de política

**Estado:** Propuesto  
**Fecha:** 2026-12-15  
**Decisores:** Equipo R1 · DevAssist  

**Contexto:**  
Para facilitar la recuperación de información mediante RAG, se requiere definir una estrategia de troceado de documentos. Los documentos de política de Atlántica Logística están compuestos por secciones y tablas, lo que puede dificultar la precisión de la recuperación si se cortan de forma arbitraria.

**Opciones consideradas:**

| Opción | Ventajas | Desventajas | Evidencia |
|--------|----------|-------------|-----------|
| Troceado por secciones | Mantiene la coherencia temática de los contenidos | Puede cortar tablas o apartados por la mitad, afectando la comprensión | 12 documentos dan 76 trozos por secciones |
| Troceado por caracteres (800 con solape de 100) | Evita cortes de tablas y mantiene contexto | Puede generar fragmentos semánticamente incompletos | 44 trozos por caracteres |

**Decisión:**  
Se adopta el troceado por secciones como estrategia principal, con un mecanismo de fallback al troceado por caracteres para evitar cortes de tablas o apartados críticos.

**Consecuencias:**  
- **Positivas:** Mejora la calidad de la recuperación de información al mantener la coherencia temática.  
- **Negativas:** Puede afectar la precisión si se cortan tablas o apartados importantes.  
- **Revisión:** Se revisará si se detectan problemas de comprensión en la recuperación de información durante pruebas de RAG.

---

### ADR-002: Fuentes para RAG

**Estado:** Propuesto  
**Fecha:** 2026-12-15  
**Decisores:** Equipo R1 · DevAssist  

**Contexto:**  
Se requiere definir qué documentos deben ser incluidos en el sistema de RAG. Algunos documentos son estáticos y de alta relevancia, mientras que otros pueden ser dinámicos o de menor importancia.

**Opciones consideradas:**

| Opción | Ventajas | Desventajas | Evidencia |
|--------|----------|-------------|-----------|
| Incluir solo documentos de política y arquitectura | Reduce ruido y mejora la calidad de las respuestas | Puede dejar fuera información útil de otros documentos | 04_guia_estilo_python.md, 05_arquitectura_referencia.md, 08_procedimiento_gestion_cambios.md |
| Incluir todos los documentos de la organización | Proporciona contexto completo | Aumenta el riesgo de ruido y respuestas no relevantes | 12 documentos totales |

**Decisión:**  
Se incluirán en RAG únicamente los documentos de política y arquitectura, excluyendo otros documentos que no sean críticos para el contexto de desarrollo y operaciones.

**Consecuencias:**  
- **Positivas:** Mejora la calidad de las respuestas al reducir ruido.  
- **Negativas:** Puede limitar la capacidad de respuesta a preguntas que requieran información de otros documentos.  
- **Revisión:** Se revisará si se detecta una necesidad de incluir otros documentos en el futuro.

---

### ADR-003: Política de abstención o permisos de documentos

**Estado:** Propuesto  
**Fecha:** 2026-12-15  
**Decisores:** Equipo R1 · DevAssist  

**Contexto:**  
Se requiere definir si ciertos documentos deben ser excluidos del uso de RAG o si se permite su inclusión bajo ciertas condiciones. Esto es especialmente relevante para documentos sensibles o de acceso restringido.

**Opciones consideradas:**

| Opción | Ventajas | Desventajas | Evidencia |
|--------|----------|-------------|-----------|
| Excluir documentos clasificados como "Interno" o "Confidencial" | Protege información sensible | Puede limitar la utilidad del sistema RAG | 04_guia_estilo_python.md, 05_arquitectura_referencia.md, 08_procedimiento_gestion_cambios.md |
| Permitir acceso a todos los documentos con control de permisos | Facilita el acceso a toda la información | Aumenta el riesgo de filtración de datos sensibles | 12 documentos totales |

**Decisión:**  
Se excluirán del uso de RAG los documentos clasificados como "Interno" o "Confidencial", garantizando que la información sensible no sea expuesta a través del sistema de RAG.

**Consecuencias:**  
- **Positivas:** Protección de información sensible y cumplimiento de políticas de seguridad.  
- **Negativas:** Puede limitar la capacidad de respuesta a ciertas preguntas que requieran información de documentos internos.  
- **Revisión:** Se revisará si se detecta una necesidad de acceso restringido a ciertos documentos, ajustando la política de permisos.