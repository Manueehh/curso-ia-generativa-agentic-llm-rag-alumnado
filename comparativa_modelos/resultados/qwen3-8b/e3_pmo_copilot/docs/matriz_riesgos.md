docs/matriz_riesgos.md

| Riesgo | Categoría | Probabilidad | Impacto | Nivel | Controles |
|--------|-----------|--------------|---------|-------|-----------|
| Sesgo en decisiones automatizadas | Algoritmo | 4 | 5 | Alto | Revisión por parte del Comité de IA antes de implementar cualquier modelo de IA en procesos críticos. |
| Violación de privacidad | Seguridad | 3 | 5 | Alto | Implementar cifrado AES-256 en reposo y TLS 1.2 en tránsito para datos Confidenciales. |
| Alucinación en respuestas | Transparencia | 4 | 4 | Alto | Revisar todas las respuestas generadas por IA sobre normativa o datos de clientes, citando la fuente documental. |
| Vulnerabilidad de sistemas | Seguridad | 3 | 5 | Alto | Aprobar cambios en entornos de producción solo con aprobación humana explícita y registro. |
| Autonomía excesiva de IA | Control | 3 | 4 | Alto | Establecer límites claros en la autonomía de los agentes de IA, con supervisión humana en procesos críticos. |
| Propiedad intelectual | Legal | 2 | 4 | Mínimo | Verificar que el uso de IA no infrinja derechos de autor, revisando el código generado por IA antes de su integración. |
| Falta de transparencia | Ética | 4 | 5 | Alto | Informar a los clientes y proveedores que interactúan con asistentes de IA que no están hablando con una persona. |
| Impacto ambiental | Sostenibilidad | 2 | 3 | Mínimo | Monitorear el consumo energético de los servidores de IA y priorizar el uso de Faro-IA sobre herramientas externas. |