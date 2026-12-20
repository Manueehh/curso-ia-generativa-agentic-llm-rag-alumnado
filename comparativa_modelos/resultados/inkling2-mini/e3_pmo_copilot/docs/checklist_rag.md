# docs/checklist_rag.md

| Criterio | Valor | Umbral | ¿Cumple? |
|---|---|---|---|
| Recuperación hit | 71.4 % | ≥ 85 % | No |
| Cita correcta | 71.4 % | ≥ 80 % | No |
| Abstención correcta | 100.0 % | 100 % | Sí |
| Respuesta correcta | 57.1 % | ≥ 80 % | No |

## Justificación de umbrales

- **Recuperación hit ≥ 85 %**: umbral del curso para asegurar que el sistema recupera la fuente correcta en la mayoría de las preguntas.
- **Cita correcta ≥ 80 %**: umbral del curso para garantizar que las citas asociadas a las respuestas son correctas.
- **Abstención correcta = 100 %**: umbral del curso; el sistema debe abstenerse correctamente cuando no hay información disponible.
- **Respuesta correcta ≥ 80 %**: umbral del curso para asegurar que las respuestas son correctas en la mayoría de los casos.

## Análisis de lo que no cumple

### Recuperación hit (71.4 % vs ≥ 85 %)
- **Causa**: 5 de 14 preguntas no recuperaron la fuente (preguntas sin fuente recuperada: coste estimado del servicio de mapas con caché, quién cubrirá el diseño en diciembre, por qué FARO-142 pasa al sprint 23, qué pide la DoR, y una pregunta adicional no detallada en los fallos).
- **Acción prevista**: revisar la estrategia de recuperación (chunking, embeddings, índice) y verificar que las fuentes relevantes están indexadas.

### Cita correcta (71.4 % vs ≥ 80 %)
- **Causa**: 5 de 14 preguntas no citaron correctamente (las mismas preguntas sin fuente recuperada, más posibles errores de cita en las que sí se recuperó).
- **Acción prevista**: revisar la generación de citas y la alineación entre la respuesta y la fuente recuperada.

### Respuesta correcta (57.1 % vs ≥ 80 %)
- **Causa**: 6 de 14 preguntas fallaron (las 6 preguntas listadas en fallos). Las respuestas obtenidas muestran errores de contenido: respuestas incompletas, respuestas que no coinciden con la esperada, o respuestas que no abstienen correctamente cuando deberían.
- **Acción prevista**: revisar la generación de respuestas, la calidad de las fuentes recuperadas y la lógica de abstención.

## Observaciones

- **Abstención correcta (100 %)**: el sistema abstuvo correctamente en las preguntas sin fuente recuperada. Sin embargo, esto no compensa los fallos de recuperación y respuesta.
- **Fallos detallados**:
  - *Hito del piloto Nortia*: la respuesta obtenida es parcialmente correcta pero incluye información extra no solicitada.
  - *Coste estimado del servicio de mapas con caché*: el sistema abstuvo, pero la fuente no fue recuperada (debería haberse recuperado).
  - *Quién cubrirá el diseño en diciembre*: la respuesta obtenida no coincide con la esperada (menciona riesgo de una sola persona en lugar de la ayuda al equipo de diseño del portal de empleados).
  - *Por qué FARO-142 pasa al sprint 23*: el sistema abstuvo, pero la fuente no fue recuperada.
  - *Qué se decidió el 17/11 sobre el piloto*: la respuesta obtenida es parcialmente correcta pero omite la congelación de alcance el 11/12.
  - *Qué pide la DoR*: el sistema abstuvo, pero la fuente no fue recuperada.