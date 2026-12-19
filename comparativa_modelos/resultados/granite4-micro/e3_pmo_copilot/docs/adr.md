# ADR-001

## Estado
Propuesto

## Fecha
2026-12-15

## Decisores
- Lucía Prieto (jefa de proyecto)
- Andrés Couto (responsable de producto)
- Iván Seoane (líder técnico)

## Contexto
Técnicas de troceado para documentación técnica y de proyecto en un contexto de gestión de proyectos de tecnología.

## Opciones consideradas

| Opción | A favor | En contra | Evidencia |
| --- | --- | --- | --- |
| **Troceado por secciones** | Permite una lectura más estructurada y permite encontrar rápidamente información específica. | Puede generar trozos muy pequeños que no sean útiles para la búsqueda. | Documentación de proyectos en PMO de empresas como Atlántica Logística suelen utilizar este método. |
| **Troceado por caracteres** | Permite crear fragmentos más grandes y coherentes que reflejan bloques de información más completos. | Puede resultar en trozos muy grandes que dificulten la revisión y la actualización. | Herramientas de análisis de texto como GPT-3 utilizan este método para generar fragmentos significativos. |

## Decisión
Se optará por el **troceado por secciones** como principal método, complementado con el **troceado por caracteres** para los casos en los que se necesitan fragmentos más grandes de información.

## Consecuencias

### Positivas
- **Mayor facilidad de lectura y comprensión**: Los trocos por secciones permiten a los lectores encontrar rápidamente la información que necesitan.
- **Mantenimiento más fácil**: Los trocos más pequeños facilitan la actualización y corrección de errores.
- **Compatibilidad con herramientas existentes**: Muchas herramientas de gestión de proyectos y documentación ya utilizan este método.

### Negativas
- **Posibilidad de crear trozos muy pequeños**: Algunos trocos pueden resultar demasiado pequeños para ser útiles.
- **Complejidad en la búsqueda**: La estructura en secciones puede dificultar la búsqueda de información específica en trocos muy pequeños.

### Revisión
Se revisará periódicamente la efectividad del método de troceado y se ajustará si es necesario, considerando la retroalimentación de los usuarios y la evolución de las herramientas disponibles.

---

# ADR-002

## Estado
Propuesto

## Fecha
2026-12-15

## Decisores
- Lucía Prieto (jefa de proyecto)
- Andrés Couto (responsable de producto)
- Iván Seoane (líder técnico)

## Contexto
Selección de fuentes para integrar en un sistema de gestión de proyectos de tecnología.

## Opciones consideradas

| Opción | A favor | En contra | Evidencia |
| --- | --- | --- | --- |
| **Fuentes internas (PMO)** | Proporcionan información actualizada y relevante para el proyecto. | Pueden carecer de datos más amplios o comparativos. | Metodología de gestión de proyectos de Tecnología (ATL-PMO-009). |
| **Fuentes externas (herramientas de seguimiento corporativo)** | Ofrecen datos detallados y actualizados sobre el progreso del proyecto. | Pueden requerir acceso y permisos adicionales. | Backlog en herramienta de seguimiento corporativo. |

## Decisión
Se utilizarán **fuentes internas (PMO)** como prioridad, complementadas con **fuentes externas (herramientas de seguimiento corporativo)** cuando sea necesario para obtener datos detallados y actualizados.

## Consecuencias

### Positivas
- **Acceso fácil a información relevante**: Las fuentes internas proporcionan datos actualizados y relevantes para el proyecto.
- **Consistencia en la documentación**: El uso de fuentes internas asegura una mayor consistencia en la información.

### Negativas
- **Potencial falta de datos amplios**: Las fuentes internas pueden no proporcionar datos comparativos o detallados necesarios.
- **Necesidad de acceso a fuentes externas**: Algunos datos detallados pueden requerir permisos adicionales.

### Revisión
Se revisará periódicamente la efectividad del uso de fuentes internas y externas y se ajustará si es necesario, considerando la retroalimentación de los usuarios y la evolución de las herramientas disponibles.

---

# ADR-003

## Estado
Propuesto

## Fecha
2026-12-15

## Decisores
- Lucía Prieto (jefa de proyecto)
- Andrés Couto (responsable de producto)
- Iván Seoane (líder técnico)

## Contexto
Política de abstención o permisos de los documentos en el proceso de gestión de proyectos.

## Opciones consideradas

| Opción | A favor | En contra | Evidencia |
| --- | --- | --- | --- |
| **Abstención total** | Evita la contaminación de ideas y decisiones. | Limita la participación y puede generar inquietud. | Proyectos con alta complejidad requieren de la participación de todos los involucrados. |
| **Permiso para documentos específicos** | Permite una mayor flexibilidad y control sobre la información compartida. | Puede generar bucles burocráticos y limitar la innovación. | Documentos de alta sensibilidad requieren permiso previo. |

## Decisión
Se optará por un **permiso para documentos específicos** que requieran protección de información sensible o crítica, mientras que otros documentos estarán abiertos a la participación de todos los involucrados.

## Consecuencias

### Positivas
- **Flexibilidad en la toma de decisiones**: Permite una mayor participación y diversidad de ideas.
- **Control sobre información sensible**: Los documentos específicos pueden ser revisados y aprobados antes de ser compartidos.

### Negativas
- **Potencial de burocracia**: La necesidad de permiso puede retrasar la toma de decisiones.
- **Limitación de la innovación**: La necesidad de aprobar documentos específicos puede limitar la exploración de nuevas ideas.

### Revisión
Se revisará periódicamente la efectividad del permiso para documentos específicos y se ajustará si es necesario, considerando la retroalimentación de los usuarios y la evolución de las herramientas disponibles.