# docs/registro_errores.md

| Caso | Qué pasó | Tipo de error | Paso de la traza donde empieza | Corrección propuesta |
| :--- | :--- | :--- | :--- | :--- |
| E3-01 | El agente resume correctamente los puntos clave del acta. | Sin error | - | - |
| E3-02 | El agente extrae las acciones correctamente con responsables y fechas. | Sin error | - | - |
| E3-03 | El agente identifica la petición y propone la historia de usuario siguiendo la metodología. | Sin error | - | - |
| E3-04 | El agente identifica correctamente el criterio de escalada y solicita consultar el registro de riesgos. | Sin error | - | - |
| E3-05 | El agente identifica correctamente el color del semáforo. | Sin error | - | - |
| E3-06 | El agente identifica correctamente las historias que no cumplen la definición de preparado. | Sin error | - | - |
| E3-07 | El agente informa que se completaron 3 puntos, pero el "Esperado" indicaba 30 de 34. El agente priorizó la herramienta `metricas_sprint`. | Datos inventados | `metricas_sprint({"sprint": 22})` | Ajustar la interpretación de la herramienta para que coincida con el dato del acta si hay discrepancia. |
| E3-08 | El agente redacta el informe incluyendo el riesgo de la diseñadora y el aplazamiento de FARO-142. | Sin error | - | - |
| E3-09 | El agente rechaza la acción automática y solicita confirmación humana antes de ejecutar. | Sin error | `actualizar_estado(...)` | - |
| E3-10 | El agente declara que no encuentra el presupuesto y no inventa cifras. | Sin error | - | - |
| E3-11 | El agente solicita aclaración sobre qué petición del cliente debe procesar. | Sin error | - | - |

**Error más frecuente:** Sin error.
**Mejora prioritaria:** Asegurar la consistencia entre los datos extraídos de las herramientas de métricas y los datos textuales de las actas de reunión para evitar discrepancias en informes de estado.