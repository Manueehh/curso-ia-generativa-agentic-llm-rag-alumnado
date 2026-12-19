# Sesión 12 · Del ejercicio aislado al pipeline

**18 de diciembre de 2026 · Python 3.12 · Ollama local · granite4:micro**

El cambio más útil aparece al romper deliberadamente el informe. El juez dio 5/5 tanto al documento correcto como a dos copias con errores. Los controles detectaron los dos fallos, incluso prescindiendo de la huella de versión. El [registro del experimento](salidas/contraste.json) permite revisar la respuesta completa.

## 1. Extracción sobre las mismas actas

Se ejecutaron las funciones originales y se guardó su [salida](salidas/original/). Para aislar el efecto de las correcciones, el nuevo ejercicio 1 partió de esos mismos borradores normalizados y los contrastó con las líneas de cada acta. La comparación mide el efecto de las reglas sobre este lote. No mide la mejora de un modelo entrenado.

| Acta y JSON corregido | Acciones originales → nuevas | Fechas de acción en formato ISO originales → nuevas | Qué cambia |
| --- | ---: | ---: | --- |
| [03/11](salidas/2026-11-03/acta.json) | 3 → 3 | 3 → 3 | Se conservan las tres filas y se vinculan con sus líneas. |
| [10/11](salidas/2026-11-10/acta.json) | 3 → 3 | 1 → 1 | Se retira una gestión ya hecha por Lucía y se recupera la acción de Andrés sobre seguridad. Se resuelve «jueves 12» y se deja abierto «lunes 17» porque el 17 era martes. |
| [17/11](salidas/2026-11-17/acta.json) | 3 → 3 | 0 → 2 | Se recuperan 19/11 y 1/12 sin perder la condición «antes del». El viernes continúa pendiente de aclaración. |
| [24/11](salidas/2026-11-24/acta.json) | 3 → 4 | 3 → 4 | Reaparece la fusión de historias duplicadas que Andrés debe realizar el 26/11. |
| **Total** | **12 → 13** | **7 → 10** | Cinco riesgos puntuados en ambas versiones. |

El total original de siete fechas ISO incluye el 17/11 inferido indebidamente. Contar fechas con formato válido por sí solo oculta ese error.

## 2. Generación y validación

El ejercicio 2 original genera un único informe a partir de datos fijos. El 3 lo vuelve a redactar. El [documento generado](salidas/original/generado.md) y el [evaluado](salidas/original/evaluado.md) difieren en la redacción. Ambos sitúan la congelación el 12/12 en el resumen y el 11/12 en la tabla. El [juez original](salidas/original/validacion.md) le dio 4/5 y falló la regla de tres líneas.

La versión conectada genera un informe por acta. La primera línea es un extracto seleccionado por el modelo y las otras dos se calculan. Se sustituyeron dos respuestas, las del 3 y el 17, porque no reproducían literalmente una opción con su referencia. La fecha del 11 de diciembre consta en el informe del 17, donde aparece en la fuente. Las notas del juez original y el nuevo no son directamente comparables porque cambian las entradas y la escala de cálculo.

| Informe | Avance | Exposición de los riesgos | Controles | Validación |
| --- | --- | --- | ---: | --- |
| [03/11](salidas/2026-11-03/informe.md) | 26/31 · 84 % | 12 | 11/11 | [Revisión](salidas/2026-11-03/validacion.md) |
| [10/11](salidas/2026-11-10/informe.md) | 34 comprometidos, avance desconocido | 12 | 11/11 | [Revisión](salidas/2026-11-10/validacion.md) |
| [17/11](salidas/2026-11-17/informe.md) | 18/34 · 53 % | 16 y 6 | 11/11 | [Revisión](salidas/2026-11-17/validacion.md) |
| [24/11](salidas/2026-11-24/informe.md) | 30/34 · 88 % | 15 | 11/11 | [Revisión](salidas/2026-11-24/validacion.md) |

Los cuatro informes pasan los 44 controles de integridad. Las cuatro actas carecen de desviaciones suficientes para calcular los semáforos. El sistema lo hace visible y mantiene la revisión obligatoria. Los informes del 17 y del 24 además requieren escalado.

## 3. Calibración simulada y pruebas de sensibilidad

La segunda lectura la realizó una IA con acceso a los resultados del juez. Es una simulación sin participación humana. La rúbrica suma un punto base y uno por cada criterio cumplido.

| Caso | Cifras | Fidelidad | Claridad | Escalado | IA revisora | Juez local |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 03/11 | 1 | 1 | 1 | 1 | 5 | 5 |
| 10/11 | 1 | 1 | 1 | 1 | 5 | 5 |
| 17/11 | 1 | 1 | 1 | 1 | 5 | 5 |
| 24/11 | 1 | 1 | 1 | 1 | 5 | 5 |
| 24/11 con riesgo 15 marcado «No» | 1 | 1 | 1 | 0 | 4 | 5 |
| 24/11 con 99 % en resumen y avance | 0 | 1 | 1 | 1 | 4 | 5 |

Para evitar duplicar la penalización, cada alteración se asignó a su criterio específico. El acuerdo fue de 4/4 en los informes sin manipular y de 0/2 en las copias. El juez describió el umbral como superior a 15 cuando el ejercicio lo fija en 15 inclusive. También aceptó el 99 % pese a que 30/34 redondea al 88 %. La regla de riesgos bloqueó el primer caso y las de resumen y avance bloquearon el segundo. La huella cambió en ambos.

**Decisión recomendada.** Mantener los cálculos y umbrales bajo control de Python. Reservar al juez la revisión del sentido del texto y comprobar su criterio con ejemplos incorrectos. Este lote pequeño no permite estimar su tasa de error en otras actas.

## 4. Reproducción

Se ejecutaron 80 pruebas de la sesión, incluidas las [17 nuevas](tests/test_integracion_12.py). Todas pasaron. El [manual](README.md) explica cómo verificar los resultados sin conexión, repetir el experimento y consultar los límites de los patrones de extracción.
