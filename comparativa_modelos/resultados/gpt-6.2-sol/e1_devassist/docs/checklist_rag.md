# Checklist de evaluación RAG

Evaluación sobre 14 preguntas con fuente y 5 sin fuente.

| Criterio | Valor | Umbral | ¿Cumple? |
|---|---:|---:|:---:|
| Recuperación | 92,9 % | ≥ 85 % | Sí |
| Cita correcta | 92,9 % | ≥ 80 % | Sí |
| Abstención correcta | 100 % | 100 % | Sí |
| Respuesta correcta | 85,7 % | ≥ 80 % | Sí |

## Justificación de los umbrales

- **Recuperación ≥ 85 %.** La fuente pertinente debe aparecer en al menos el 85 % de las preguntas con fuente para que el asistente pueda fundamentar sus respuestas.
- **Cita correcta ≥ 80 %.** La cita debe identificar correctamente la fuente en al menos el 80 % de los casos evaluados para que el equipo pueda verificar la respuesta.
- **Abstención correcta del 100 %.** El asistente debe abstenerse en todas las preguntas sin fuente para evitar dar indicaciones sin respaldo documental.
- **Respuesta correcta ≥ 80 %.** Al menos el 80 % de las respuestas evaluadas deben coincidir con lo esperado para que el equipo pueda aplicar la guía y la arquitectura de referencia.

## Incidencias observadas

Todos los criterios cumplen los umbrales del curso.

- **Reglas de Ruff en ATL-DES-004.** La fuente no se recuperó y el asistente respondió «No consta en la documentación». La acción prevista es revisar la recuperación de ATL-DES-004 con esa consulta y comprobar que la respuesta enumere las reglas E, F, I, B y UP.
- **Redondeo.** El caso figura en la lista de fallos, pero la respuesta coincide con lo esperado. Usa `ROUND_HALF_UP` a dos decimales y solo al final del cálculo. Conviene revisar su clasificación.