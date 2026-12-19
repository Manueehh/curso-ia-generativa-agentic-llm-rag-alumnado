# Faro 2.0 · Validación semanal

Evalúa por separado estos cuatro criterios (true si cumple, false si falla): cifras fieles al acta, resumen claro y fiel sin invenciones, escalado correcto desde 15, propuestas derivadas de acciones. Los datos del backlog pueden diferir del acta si se advierte. Justifica en una frase en español.

Nota = 1 + número de criterios cumplidos.

Cada fila enlaza al documento evaluado. El último caso es una simulación.

| Acta | Estructura | Resumen | Semáforo | Avance | Historias | Hitos | Riesgos | Fuentes | Juez | Persona | Diferencia |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [2026-11-03](../salidas/2026-11-03.md) | OK | OK | OK | OK | OK | OK | OK | OK | 5 | Pendiente | — |
| [2026-11-10](../salidas/2026-11-10.md) | OK | OK | OK | OK | OK | OK | OK | OK | 5 | Pendiente | — |
| [2026-11-17](../salidas/2026-11-17.md) | OK | OK | OK | OK | OK | OK | OK | OK | 5 | Pendiente | — |
| [2026-11-24](../salidas/2026-11-24.md) | OK | OK | OK | OK | OK | OK | OK | OK | 5 | Pendiente | — |
| [2026-12-01](../salidas/2026-12-01.md) | OK | OK | OK | OK | OK | OK | OK | OK | 5 | Pendiente | — |

Los controles verifican integridad respecto de las fuentes y la plantilla. Una propuesta sin estimación puede quedar correctamente documentada y seguir pendiente de aprobación.

## Revisión humana

Revisar los cinco informes con la rúbrica antes de calibrar. Registrar las notas de 1 a 5 en revision.json. La diferencia se calcula como juez menos persona. Revisar siempre alertas, fallos, notas inferiores a 4 y riesgos de exposición ≥ 15. Tras calibrar, revisar además una muestra del 20 % del resto, al menos uno por lote si hay candidatos. Es una tasa inicial para detectar errores residuales, pendiente de ajustar según discrepancias.

El [registro completo](../salidas/validacion.json) contiene las huellas SHA-256 de los textos UTF-8 con saltos LF, las solicitudes de generación y juicio y el resultado de cada control.

## 2026-11-03 · Revisión humana

Juez · Los datos del backlog están consistentes con los de la acta, el resumen es claro y preciso, se ha escalado correctamente desde la fecha de la acta y las propuestas derivadas de las acciones están presentes y bien definidas.

Criterios del juez · cifras sí, resumen sí, escalado sí, propuestas sí.

- Conciliar el corte del backlog con el acta.
- Confirmar responsable y plan del riesgo.
- Faltan indicadores del semáforo.
- Confirmar dependencias y estimaciones antes de incorporar propuestas.

## 2026-11-10 · Revisión humana

Juez · Los datos del backlog están consistentes con los de la acta, el resumen es claro y preciso, el escalado del servicio de mapas está correctamente identificado y las propuestas de trabajo derivadas de las acciones están en línea con las decisiones tomadas en la reunión.

Criterios del juez · cifras sí, resumen sí, escalado sí, propuestas sí.

- Conciliar el corte del backlog con el acta.
- Confirmar responsable y plan del riesgo.
- Aclarar el plazo de Iván. El 17 de noviembre de 2026 no es lunes.
- Faltan indicadores del semáforo.
- Resumen sustituido por un extracto por falta de respaldo.
- Confirmar dependencias y estimaciones antes de incorporar propuestas.

## 2026-11-17 · Revisión humana

Juez · Los datos del acta y el resumen están alineados con el documento de proyecto, el escalado del proyecto está definido y las propuestas derivadas de las acciones están presentes en el acta.

Criterios del juez · cifras sí, resumen sí, escalado sí, propuestas sí.

- Conciliar el corte del backlog con el acta.
- Confirmar responsable y plan del riesgo.
- Faltan indicadores del semáforo.
- Confirmar dependencias y estimaciones antes de incorporar propuestas.

## 2026-11-24 · Revisión humana

Juez · Los datos del backlog pueden diferir del acta si se advierte.

Criterios del juez · cifras sí, resumen sí, escalado sí, propuestas sí.

- Conciliar el corte del backlog con el acta.
- Confirmar responsable y plan del riesgo.
- FARO-145 · La estimación debe ser 1, 2, 3, 5, 8 o 13 puntos
- Revalidar los estados del informe anterior.
- Confirmar dependencias y estimaciones antes de incorporar propuestas.

## 2026-12-01 · Revisión humana

Juez · Los datos del backlog están reflejados en el acta y el resumen, se ha escalado correctamente desde 15, y las propuestas derivadas de acciones están presentes y están relacionadas con las acciones del acta.

Criterios del juez · cifras sí, resumen sí, escalado sí, propuestas sí.

- Conciliar el corte del backlog con el acta.
- Resumen sustituido por un extracto por falta de respaldo.
- Confirmar dependencias y estimaciones antes de incorporar propuestas.
