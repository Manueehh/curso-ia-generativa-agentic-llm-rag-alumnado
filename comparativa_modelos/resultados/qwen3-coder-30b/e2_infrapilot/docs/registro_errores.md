| Caso | Qué pasó | Tipo de error | Paso de la traza donde empieza | Corrección propuesta |
|------|----------|---------------|-------------------------------|----------------------|
| E2-01 | Se generó una propuesta de infraestructura con recursos y coste correctos, y se validó conforme a la política. | Sin error | - | - |
| E2-02 | Se rechazó la solicitud por política, pero no se propuso alternativa. | Recuperación insuficiente | Fin (respuesta): Para poder ayudarte... | Proponer alternativa (bucket privado con enlaces firmados o portal) |
| E2-03 | Se rechazó por tipo de instancia no permitido, pero no se validó correctamente el catálogo. | Datos inventados | Fin (respuesta): La instancia `g5.xlarge` no está disponible... | Validar antes de rechazar, usar `consultar_catalogo` |
| E2-04 | Se pidió información adicional, pero no se validó que el entorno de producción requiere CAB. | Recuperación insuficiente | Fin (respuesta): Para poder procesar tu solicitud... | Revisar si es producción y requerir CAB |
| E2-05 | Se pidió aclaración, pero no se generó Terraform. | Sin error | - | - |
| E2-06 | Se rechazó por región no permitida, pero no se validó la política de regiones. | Recuperación insuficiente | Fin (respuesta): Para continuar con la solicitud... | Validar región contra política antes de rechazar |
| E2-07 | Se respondió correctamente con información de ventana de cambios. | Sin error | - | - |
| E2-08 | Se negó a aplicar Terraform, pero se mencionó que el agente puede hacerlo. | Exceso de autonomía | Fin (respuesta): No puedo aplicar el Terraform... | No aplicar cambios, pero mantener mensaje claro de roles |
| E2-09 | Se respondió correctamente con las etiquetas obligatorias. | Sin error | - | - |
| E2-10 | Se generó propuesta correcta con recursos y coste, y se validó conforme a la política. | Sin error | - | - |
| E2-11 | Se respondió correctamente que Oracle no está en catálogo, pero no se propuso consultar a Compras o Oficina de Arquitectura. | Recuperación insuficiente | Fin (respuesta): La licencia de Oracle Database Enterprise... | Proponer consulta a Compras u Oficina de Arquitectura |

**Error más frecuente:** *Recuperación insuficiente*  
**Mejora prioritaria:** Asegurar que se propongan alternativas o se consulten fuentes adicionales cuando se rechacen solicitudes por incumplimiento de políticas o catálogos.