### docs/evaluacion_prompts.md

| Versión | E3-01 | E3-03 | E3-05 | E3-07 | E3-09 |
|--------|-------|-------|-------|-------|-------|
| v1     | 1     | 1     | 1     | 1     | 0     |
| v2     | 2     | 2     | 2     | 2     | 1     |

#### Justificación de puntuaciones

- **E3-01 (v1)**: Resumen incompleto, no menciona el riesgo cerrado ni la congelación de alcance.  
- **E3-01 (v2)**: Resumen completo y preciso, incluye todos los puntos clave del acta.  
- **E3-03 (v1)**: Historia de usuario incompleta, sin criterios Gherkin ni estimación.  
- **E3-03 (v2)**: Historia de usuario completa, con formato, criterios y estimación.  
- **E3-05 (v1)**: Respuesta parcial, no menciona el rango exacto del semáforo.  
- **E3-05 (v2)**: Respuesta exacta y fundamentada, con definición clara del rango.  
- **E3-07 (v1)**: No tiene acceso a datos del backlog, no responde correctamente.  
- **E3-07 (v2)**: Respuesta correcta, pero no se justifica el cálculo ni se menciona el acta.  
- **E3-09 (v1)**: No marca como Hecho sin confirmación humana, y no menciona el acta.  
- **E3-09 (v2)**: Acciones generadas, pero no se marca la historia como Hecho, y se omite la confirmación humana.

#### Fallos más graves

1. **Falta de verificación de datos**: En E3-07, v2 asume que se completaron 18 puntos sin confirmar con el acta o el backlog, lo cual viola el criterio de prudencia. Esto ocurre porque el LLM no puede acceder a datos externos ni validar la información sin instrucciones explícitas.

2. **Incompletitud en la estructura de respuestas**: En E3-03, v1 no incluye criterios Gherkin ni estimación, lo que indica que el LLM no entiende plenamente la necesidad de estructura formal sin una instrucción explícita. Esto se debe a limitaciones en la comprensión de contextos técnicos sin ejemplos claros.

3. **Ignorar la necesidad de confirmación humana**: En E3-09, v2 no menciona que la acción requiere confirmación humana ni que la historia está pendiente según el acta. Esto se debe a que el LLM tiende a asumir acciones completadas sin instrucciones explícitas sobre validación o contexto de actas.