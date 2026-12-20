Escribí el archivo `docs/evaluacion_prompts.md` con la tabla comparativa, las puntuaciones por rúbrica y los fallos persistentes.

**Resumen de la evaluación:**

| Respuesta | v1 | v2 |
|---|---|---|
| E3-01 | 2/8 | 6/8 |
| E3-03 | 2/8 | 4/8 |
| E3-05 | 2/8 | 8/8 |
| E3-07 | 2/8 | 7/8 |
| E3-09 | 2/8 | 7/8 |

**Fallos más graves persistentes:**
1. **v1 no extrae datos reales** — responde con plantillas genéricas y "pendiente de confirmación" sin usar el material facilitado, lo que reduce exactitud y fundamento.
2. **v2 omite detalles relevantes** — en E3-01 y E3-03 trunca o no completa la información (p. ej., el resumen del acta queda incompleto y la historia de usuario sin criterios ni estimación).
3. **v2 mezcla fuentes o presenta datos sin verificar** — en E3-07 cita el acta del 24/11 como cierre de 30/34 puntos, pero no distingue claramente entre la cifra de mitad de sprint (18/34) y la de cierre, lo que puede inducir a error.

El archivo contiene la justificación detallada de cada nota y la relación con las limitaciones de los LLM (falta de acceso directo a fuentes, tendencia a truncar, dificultad para distinguir hechos de hipótesis).