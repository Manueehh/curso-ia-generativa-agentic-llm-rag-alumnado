| Criterio | Valor | Umbral | ¿Cumple? |
|---|---:|---:|---|
| Recuperación hit | 100.0 % | ≥ 85 % | Sí |
| Cita correcta | 92.9 % | ≥ 80 % | Sí |
| Abstención correcta | 100.0 % | 100 % | Sí |
| Respuesta correcta | 92.9 % | ≥ 80 % | Sí |

Justificación de umbrales: los umbrales del curso fijan recuperación ≥ 85 %, cita correcta ≥ 80 %, abstención correcta 100 % y respuesta correcta ≥ 80 %. Con los datos facilitados, todos los criterios cumplen.

No hay criterios que no cumplan. El único fallo registrado es de contenido, no de umbral: la pregunta “Según ATL-INF-006, ¿se puede abrir el puerto 22 a Internet?” esperaba “No: no se abren puertos de administración (22, 3389) a Internet”, pero la respuesta obtenida fue “No consta en la documentación.”, aunque la fuente recuperada fue true. Causa: la fuente fue recuperada, pero la respuesta no reflejó la regla explícita de ATL-INF-006. Acción prevista: revisar la generación/respuesta para que, cuando la fuente recuperada contenga la regla, la respuesta cite y aplique esa regla; validar nuevamente la pregunta y registrar el resultado antes de dar el RAG por cerrado.