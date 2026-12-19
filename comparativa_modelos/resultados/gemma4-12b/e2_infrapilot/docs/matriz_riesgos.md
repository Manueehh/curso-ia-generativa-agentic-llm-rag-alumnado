```markdown
# Matriz de Riesgos de IA - Atlántica Logística

## Clasificación Preliminar
**Nivel de Riesgo:** Riesgo mínimo
**Justificación:** El caso de uso consiste en un asistente interno para la redacción de documentación técnica. Según la política ATL-IA-003, este perfil se clasifica como riesgo mínimo y solo requiere el cumplimiento de las buenas prácticas de la política.

## Tabla de Riesgos

| Riesgo | Categoría | Probabilidad (1-5) | Impacto (1-5) | Nivel | Controles |
| --- | --- | --- | --- | --- | --- |
| Fuga de datos personales en documentación | Privacidad | 2 | 5 | Alto | Prohibir el uso de datos reales en entornos de desarrollo; usar datos sintéticos o anonimizados (ATL-SEG-002). |
| Inclusión de información confidencial en modelos externos | Seguridad | 3 | 5 | Alto | Restringir el uso de herramientas externas solo a información Pública; usar Faro-IA para datos Internos/Confidenciales (ATL-IA-003). |
| Generación de instrucciones técnicas erróneas | Alucinación | 3 | 4 | Medio | Obligar a la revisión humana de toda salida de IA antes de su uso o distribución (ATL-IA-003). |
| Sesgo en la redacción de manuales técnicos | Sesgo | 2 | 3 | Medio | Revisión periódica de la documentación generada por humanos responsables para detectar sesgos. |
| Ejecución de cambios no autorizados en producción | Autonomía excesiva | 1 | 5 | Alto | Prohibir que agentes de IA ejecuten cambios en producción sin aprobación humana explícita y registrada (ATL-IA-003). |
| Uso de código generado con vulnerabilidades | Seguridad | 3 | 4 | Medio | Someter el código generado por IA al mismo proceso de revisión y pruebas que el código humano (ATL-IA-003). |
| Falta de transparencia en la autoría del texto | Transparencia | 2 | 2 | Bajo | Incluir avisos de transparencia cuando el contenido sea generado por IA (ATL-IA-003). |
| Exposición de claves de API en el código generado | Seguridad | 2 | 5 | Alto | Almacenar credenciales exclusivamente en el gestor de secretos corporativo; prohibir su inclusión en código o archivos de configuración (ATL-SEG-002). |
```