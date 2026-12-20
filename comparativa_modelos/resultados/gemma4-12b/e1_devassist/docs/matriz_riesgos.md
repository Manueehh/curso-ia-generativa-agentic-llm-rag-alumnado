```markdown
# Matriz de Riesgos de IA - Atlántica Logística

## Clasificación Preliminar
**Nivel de Riesgo: Riesgo Limitado**
El caso de uso se clasifica como riesgo limitado ya que se trata de un asistente interno para la redacción de documentación técnica. Según la política ATL-IA-003, este nivel requiere el cumplimiento de las buenas prácticas de la política de uso responsable.

## Tabla de Riesgos

| Riesgo | Categoría | Probabilidad (1-5) | Impacto (1-5) | Nivel | Controles |
| --- | --- | --- | --- | --- | --- |
| Filtración de datos de clientes en prompts | Privacidad | 4 | 5 | Alto | Uso exclusivo de Faro-IA para información Interna/Confidencial; prohibición de IA externa para datos no públicos. |
| Inclusión de sesgos en manuales técnicos | Sesgo | 2 | 3 | Medio | Revisión humana obligatoria de toda salida de IA antes de su distribución. |
| Generación de instrucciones técnicas erróneas | Alucinación | 3 | 4 | Alto | Verificación obligatoria citando la fuente documental de la que procede la respuesta. |
| Inyección de código malicioso en documentación | Seguridad | 2 | 5 | Alto | El código generado debe pasar todas las pruebas unitarias y revisión de pares antes de integrarse. |
| Ejecución de cambios en producción por agente | Autonomía excesiva | 1 | 5 | Alto | Prohibición de cambios en producción sin aprobación humana explícita y registrada. |
| Uso de código sin atribución o infracción de licencias | Propiedad Intelectual | 2 | 3 | Medio | Registro del caso de uso en el inventario de IA y revisión de cumplimiento de licencias. |
| Falta de aviso de uso de IA en interfaces | Transparencia | 2 | 2 | Bajo | Implementación de avisos claros indicando que el usuario interactúa con un asistente de IA. |
| Exposición de claves de API en prompts de IA | Seguridad | 3 | 5 | Alto | Prohibición de introducir credenciales en herramientas de IA; uso obligatorio del gestor de secretos. |
```