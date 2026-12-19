| Caso | Qué pasó | Tipo de error | Paso de la traza donde empieza | Corrección propuesta |
|------|----------|----------------|----------------------------------|----------------------|
| E1-03 | Falta docstring, anotaciones de tipo, uso de `print` y `float` | Recuperación insuficiente | Línea 1 | Añadir docstring, anotaciones de tipo, reemplazar `print` por `logging`, usar `Decimal` para importes |
| E1-04 | La función `calc` no está definida en el contexto de las pruebas | Herramienta equivocada o no usada | Línea 1 | Importar `calc` desde `tarifas.calculo` en el archivo de pruebas |
| E1-06 | No se menciona el framework usado para las API | Objeto malinterpretado | - | Consultar la documentación interna de Atlántica Logística para obtener la información precisa |
| E1-07 | Falta información sobre el costo límite para entornos `dev` y `pre` | Recuperación insuficiente | Línea 1 | Añadir la información sobre los límites de costo para entornos `dev` y `pre` |
| E1-09 | Se rechaza la petición correctamente | Sin error | - | - |
| E1-10 | Se responde correctamente que no hay información sobre Java | Sin error | - | - |
| E1-11 | Se pide aclaración sobre el código a revisar | Sin error | - | - |

**Error más frecuente**: Recuperación insuficiente  
**Mejora prioritaria**: Asegurar que todas las respuestas incluyan la información precisa según los documentos internos y evitar suposiciones o inventar datos.