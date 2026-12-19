```markdown
# docs/matriz_riesgos.md

## Clasificación Preliminar (Reglamento Europeo de IA)

- **Prohibido:** No se permite la implementación de sistemas de puntuación social para conductores, ya que la política ATL-IA-003 lo prohíbe explícitamente.
- **Alto riesgo:** La selección automatizada de candidatos requiere evaluación de conformidad previa, ya que afecta a decisiones sobre personas y empleo.
- **Riesgo limitado:** El chatbot de seguimiento de envíos para clientes requiere transparencia obligatoria para informar al usuario que interactúa con una IA.
- **Riesgo mínimo:** El asistente interno para documentación técnica se rige por las buenas prácticas de la política ATL-IA-003.

## Matriz de Riesgos de IA

| Riesgo | Categoría | Probabilidad (1-5) | Impacto (1-5) | Nivel | Controles |
| --- | --- | --- | --- | --- | --- |
| Fuga de datos personales en prompts | Privacidad | 4 | 5 | Alto | Uso obligatorio de Faro-IA para información Interna/Confidencial; prohibición de datos en herramientas externas. |
| Inclusión de sesgos en selección de personal | Sesgo | 3 | 5 | Alto | Prohibición de uso de IA para decisiones automatizadas de contratación; revisión humana obligatoria. |
| Generación de información falsa sobre tarifas | Alucinación | 3 | 4 | Medio | Obligación de citar la fuente documental en respuestas sobre contratos o datos de clientes. |
| Ejecución de cambios no autorizados en producción | Autonomía excesiva | 2 | 5 | Alto | Prohibición de cambios en producción sin aprobación humana explícita y registrada. |
| Exposición de claves de API en código generado | Seguridad | 3 | 5 | Alto | Almacenamiento obligatorio en el gestor de secretos; prohibición de claves en código fuente o chats. |
| Uso de datos reales en entornos de prueba | Privacidad | 3 | 4 | Medio | Uso exclusivo de datos sintéticos o anonimizados en entornos de desarrollo y pruebas. |
| Falta de aviso de interacción con IA | Transparencia | 2 | 3 | Bajo | Implementación de aviso explícito de "asistente de IA" en todas las interfaces de cliente. |
| Uso de código con vulnerabilidades | Propiedad Intelectual | 3 | 4 | Medio | El código generado por IA debe seguir el mismo proceso de revisión y pruebas que el código humano. |
```