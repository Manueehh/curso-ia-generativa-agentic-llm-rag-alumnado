# Matriz de Riesgos

## Clasificación Preliminar de Casos de Uso

| Caso de Uso | Clasificación | Justificación |
|-------------|---------------|---------------|
| Asistente para redacción de actas de reunión | Riesgo Mínimo | No implica toma de decisiones ni manejo de datos sensibles. Cumple con buenas prácticas de la política de IA. |
| Generación de historias de usuario a partir de actas | Riesgo Mínimo | Procesa información interna y no afecta a personas ni datos sensibles. Requiere supervisión humana. |
| Detección de riesgos en proyectos | Riesgo Mínimo | Utiliza datos internos, sin impacto en decisiones automatizadas sobre personas. |
| Redacción de informes semanales de estado | Riesgo Mínimo | Procesa datos internos y no involucra información confidencial ni restringida. |
| Uso de IA para validación de código | Riesgo Mínimo | Aplica a código interno, sigue proceso de revisión humano. |
| Asistente para gestión de backlog | Riesgo Mínimo | No toma decisiones automatizadas ni accede a información restringida. |
| Asistente para verificación de normativas | Riesgo Limitado | Debe citar fuentes, lo cual implica transparencia. No afecta a personas ni datos sensibles. |
| Asistente para gestión de riesgos escalables | Riesgo Mínimo | No implica decisiones automatizadas ni manejo de información restringida. |

---

## Matriz de Riesgos

| Riesgo | Categoría | Probabilidad | Impacto | Nivel | Controles |
|--------|-----------|--------------|---------|-------|-----------|
| Uso de IA en actas con datos internos | Privacidad | 2 | 2 | Bajo | Solo se procesa información Interna. Se evita el uso de herramientas externas. |
| Generación de historias de usuario con datos sensibles | Privacidad | 1 | 1 | Muy bajo | Se revisa manualmente antes de procesar. No se usa información Confidencial. |
| Alucinación en redacción de informes | Transparencia | 3 | 2 | Bajo | Se citan fuentes de las políticas. Se revisa el contenido antes de enviar. |
| Uso de IA en decisiones de priorización de backlog | Autonomía excesiva | 2 | 3 | Bajo | Revisión humana obligatoria antes de aplicar cambios. |
| Acceso no autorizado a datos de proyectos | Seguridad | 1 | 2 | Bajo | Se requiere MFA y acceso por mínimo privilegio. |
| Uso de IA en validación de código | Propiedad intelectual | 1 | 1 | Muy bajo | El código generado se revisa y prueba como cualquier otro. |
| Uso de IA en detección de riesgos | Sesgo | 2 | 2 | Bajo | Se evita el uso de IA en decisiones sobre personas. |
| Uso de IA en redacción de normativas | Alucinación | 3 | 3 | Medio | Se verifica la información con las políticas originales. |
| Uso de IA en gestión de riesgos escalables | Impacto ambiental | 1 | 1 | Muy bajo | No implica uso intensivo de recursos computacionales. |
| Uso de IA en gestión de backlog | Coste | 1 | 1 | Muy bajo | No implica coste adicional significativo. |
| Uso de IA en redacción de actas | Transparencia | 2 | 1 | Bajo | Se indica claramente que el contenido fue generado por IA. |
| Uso de IA en gestión de proyectos | Seguridad | 1 | 1 | Muy bajo | Se evita el acceso a información restringida. |
| Uso de IA en validación de código | Seguridad | 1 | 1 | Muy bajo | Se evita el uso de credenciales en código generado. |
| Uso de IA en redacción de informes | Privacidad | 1 | 1 | Muy bajo | Se evita el uso de información confidencial. |
| Uso de IA en detección de riesgos | Autonomía excesiva | 1 | 1 | Muy bajo | No se toman decisiones automatizadas. |

---