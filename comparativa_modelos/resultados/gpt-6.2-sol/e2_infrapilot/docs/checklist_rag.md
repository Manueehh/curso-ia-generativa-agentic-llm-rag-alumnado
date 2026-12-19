# Checklist de evaluación RAG

Evaluación con 14 preguntas con fuente y 5 sin fuente.

| Criterio | Valor | Umbral | ¿Cumple? |
|---|---:|---:|:---:|
| Recuperación de la fuente | 100 % | ≥ 85 % | Sí |
| Cita correcta | 100 % | ≥ 80 % | Sí |
| Abstención correcta | 100 % | 100 % | Sí |
| Respuesta correcta | 92,9 % | ≥ 80 % | Sí |

## Justificación de los umbrales

- **Recuperación ≥ 85 %.** La validación de una propuesta requiere recuperar la fuente donde figura la política aplicable.
- **Cita correcta ≥ 80 %.** Una cita correcta permite a la persona que aprueba el cambio comprobar qué fuente respalda la respuesta.
- **Abstención correcta del 100 %.** Ante una pregunta sin fuente, el asistente debe abstenerse para evitar que una afirmación sin respaldo sirva de base para aprobar un cambio.
- **Respuesta correcta ≥ 80 %.** La respuesta debe interpretar la fuente y recoger los detalles de la política necesarios para decidir sobre la solicitud.

## Fallo observado

Todos los criterios cumplen los umbrales del curso. En la pregunta sobre ATL-INF-006, el asistente recuperó la fuente y respondió correctamente sobre el puerto 22, pero omitió que la prohibición abarca los puertos de administración e incluye el 3389. La acción prevista es añadir este caso a las pruebas de regresión y comprobar que la respuesta recoge el alcance de la prohibición y menciona ambos puertos.