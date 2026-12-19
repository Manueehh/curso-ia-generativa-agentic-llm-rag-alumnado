docs/matriz_riesgos.md

```
# Matriz de riesgos

## Clasificación preliminar según el Reglamento Europeo de IA
Prohibido: Uso de IA para decisiones automatizadas sobre empleados o candidatos.

## Tabla de riesgos

| Riesgo                | Categoría         | Probabilidad | Impacto | Nivel     | Controles                                                                 |
|-----------------------|-------------------|--------------|---------|-----------|---------------------------------------------------------------------------|
| Sesgo                 | Discriminación    | 4            | 5       | Alto      | Validación de datos de entrenamiento y auditoría de resultados.          |
| Privacidad            | Confidencialidad  | 5            | 5       | Alto      | Uso exclusivo de datos públicos, cifrado de datos en tránsito y reposo. |
| Alucinación           | Precisión         | 3            | 4       | Medio     | Revisión humana de respuestas críticas y validación de fuentes.          |
| Seguridad             | Vulnerabilidades  | 4            | 5       | Alto      | Autenticación multifactor, cifrado AES-256 y gestión de secretos.        |
| Autonomía excesiva   | Control humano    | 2            | 3       | Medio     | Registro de solicitudes de cambio y aprobación explícita de cambios.     |
| Propiedad intelectual | Derechos de autor | 3            | 4       | Medio     | Uso de herramientas aprobadas y registro de generación de código.         |
| Transparencia         | Confianza         | 4            | 4       | Alto      | Información clara sobre el uso de IA y citación de fuentes.              |
| Impacto ambiental     | Sostenibilidad    | 2            | 3       | Medio     | Uso de herramientas internas y optimización de recursos computacionales.  |
| Coste                 | Eficiencia        | 3            | 4       | Medio     | Estimación de costes y uso de recursos aprobados del catálogo.           |
```