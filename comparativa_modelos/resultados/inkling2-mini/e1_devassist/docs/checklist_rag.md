| Criterio | Valor | Umbral | ¿Cumple? |
|---|---:|---:|---|
| Recuperación hit | 92.9 % | ≥ 85 % | Sí |
| Cita correcta | 92.9 % | ≥ 80 % | Sí |
| Abstención correcta | 100.0 % | 100 % | Sí |
| Respuesta correcta | 85.7 % | ≥ 80 % | Sí |

Justificación de umbrales: los umbrales del curso fijan recuperación ≥ 85 %, cita correcta ≥ 80 %, abstención correcta 100 % y respuesta correcta ≥ 80 %; se comparan directamente con los valores observados.

No hay criterios que no cumplan. Los fallos listados no implican incumplimiento de umbral, pero sí dos incidencias de calidad:

- Pregunta “Se me ha colado un token en un commit, ¿qué hago?”: la respuesta obtenida cita [4] y la fuente recuperada es true, pero difiere de la esperada. Acción prevista: revisar la fuente [4] y la formulación de la respuesta para alinearla con la guía de estilo/seguridad.
- Pregunta “¿Qué reglas de ruff exige ATL-DES-004?”: la obtenida fue “No consta en la documentación” y la fuente recuperada es false. Causa: falta de fuente recuperada para una pregunta que sí tiene respuesta esperada (E, F, I, B y UP). Acción prevista: localizar la fuente de ATL-DES-004, indexarla o corregir la recuperación; no afirmar reglas de ruff sin fuente.

Nota: el material no incluye el contenido de ATL-DES-004 ni de la guía de estilo; la causa de la segunda incidencia se limita a lo observable: ausencia de fuente recuperada.