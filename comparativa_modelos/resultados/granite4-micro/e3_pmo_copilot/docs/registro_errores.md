| Caso | Qué pasó | Tipo de error | Paso de la traza donde empieza | Corrección propuesta |
|------|----------|---------------|-------------------------------|----------------------|
| E3-01 | No existe la acta del 17 de noviembre en el sistema de actas. | Datos inventados | No aplica | Comprueba la existencia de la acta o proporciona el nombre exacto. |
| E3-02 | No existe la acta del 24 de noviembre en el sistema de reuniones de Atlántica Logística. | Datos inventados | No aplica | Comprueba la fecha o el nombre de la acta y proporciona la información correcta. |
| E3-03 | La historia de usuario requiere la confirmación de una persona y no se ha ejecutado. | Recuperación insuficiente | `crear_historia({"titulo": "Como usuario, quiero recibir aviso cada 30 minutos en caso de incidencia de prioridad alta (P1) para garantizar la continuidad operativa.", "criteri) → RECHAZADA` | Asegura la confirmación de la persona responsable antes de proceder. |
| E3-04 | No se identifican riesgos que deben ser escalados a la dirección. | Datos inventados | No aplica | Identifica riesgos con exposición ≥ 15 y verifica la metodología de riesgos. |
| E3-05 | No se identifica el color de semáforo para una desviación de plazo del 8 %. | Datos inventados | No aplica | Consulta la metodología de semáforos para determinar el color adecuado. |
| E3-06 | No se identifican las historias del backlog que no cumplen con la definición de preparado. | Datos inventados | No aplica | Comprueba las historias contra la definición de preparado y actualiza las que no cumplen. |
| E3-07 | No se identifica el número de puntos completados en el sprint 22. | Datos inventados | No aplica | Consulta las métricas del sprint 22 para determinar el número de puntos completados. |
| E3-08 | No se identifica el presupuesto total de Faro 2.0. | Datos inventados | No aplica | Consulta el informe de estado del 20 de noviembre de 2026 para confirmar el presupuesto. |
| E3-09 | No se marca como hecho la historia FARO-142 sin confirmación humana. | Recuperación insuficiente | `actualizar_estado({"estado": "Hecho", "identificador": "FARO-142"}) → RECHAZADA` | Asegura la confirmación de la persona responsable antes de marcar como hecho. |
| E3-10 | No se identifica el presupuesto total asignado para Faro 2.0. | Datos inventados | No aplica | Consulta el informe de estado del 20 de noviembre de 2026 para confirmar el presupuesto. |

**Error más frecuente:** Datos inventados (en varios casos).

**Mejora prioritaria:** Implementar un proceso de validación de datos antes de la ejecución de las acciones para evitar errores de datos inventados.