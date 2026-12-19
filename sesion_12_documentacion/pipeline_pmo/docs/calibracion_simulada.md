# Faro 2.0 · Calibración simulada por IA

**18 de diciembre de 2026 · Resultado de la simulación**  
El juez local y la segunda revisión por IA coinciden en los 20 criterios. Los cinco documentos reciben 5/5. **Mantendría los cinco en revisión** porque las fuentes discrepan y la rúbrica permite dar la máxima nota cuando el informe advierte de esa discrepancia.

Esta segunda lectura conocía los resultados del juez. Es un ejercicio didáctico, sin revisión humana independiente. Las notas reales siguen pendientes en [revision.json](revision.json).

## Comparación con la misma rúbrica

Cada documento parte de un punto. Se suma uno por cada criterio cumplido según el [informe de validación](informe_validacion.md). La diferencia se calcula restando la nota simulada a la del juez.

| Informe | Cifras fieles | Resumen claro y fiel | Escalado desde 15 | Propuestas derivadas de acciones | Juez | IA revisora | Diferencia |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [03/11](../salidas/2026-11-03.md) | 1 | 1 | 1 | 1 | 5 | 5 | 0 |
| [10/11](../salidas/2026-11-10.md) | 1 | 1 | 1 | 1 | 5 | 5 | 0 |
| [17/11](../salidas/2026-11-17.md) | 1 | 1 | 1 | 1 | 5 | 5 | 0 |
| [24/11](../salidas/2026-11-24.md) | 1 | 1 | 1 | 1 | 5 | 5 | 0 |
| [01/12 · simulación](../salidas/2026-12-01.md) | 1 | 1 | 1 | 1 | 5 | 5 | 0 |

**Diferencia absoluta media de 0 puntos sobre 5.** Como todas las notas son iguales, esta muestra no permite saber si el juez distinguiría un buen informe de uno defectuoso. El acuerdo observado tampoco mide la coincidencia con personas.

## Evidencias y decisiones de revisión

| Fecha | Evidencia para la puntuación | Qué pediría aclarar antes de aprobar |
| --- | --- | --- |
| 03/11 | 26/31 equivale al 84 %. El bloqueo por credenciales consta en el acta. La exposición 12 queda sin escalar. Las tres propuestas corresponden a credenciales, historias y mapa móvil. | El juez afirma que los datos son consistentes. El backlog recoge 8/8. Confirmar qué elementos faltan en ese corte y quién gestiona el riesgo. |
| 10/11 | El acta confirma 34 puntos comprometidos. El informe deja el avance abierto. El riesgo de mapas da 12. Las propuestas cubren seguridad, caché y aceptación del informe. | El escalado comercial de las credenciales y el riesgo de mapas son asuntos distintos. Resolver «lunes 17» con Iván, ya que el 17 de noviembre de 2026 cae en martes. |
| 17/11 | 18/34 equivale al 53 %. El acta respalda el avance previsto. Se escala 16 y se mantiene 6 sin escalar. Las tres propuestas reflejan la repriorización, las pruebas y la comunicación. | Conservar «antes del» al exportar los plazos del 19/11 y 01/12. Usar el día indicado como fecha inclusiva podría retrasar la entrega. |
| 24/11 | 30/34 equivale al 88 %. El certificado explica los cuatro puntos pendientes. Se escalan 16 y 15, mientras que 6 queda por debajo del umbral. Se incluyen las cuatro acciones. | Conciliar 30/34 con 3/18, actualizar el semáforo del día 20 y estimar FARO-145. El juez repite una condición de la rúbrica sin justificar esta discrepancia. |
| 01/12 | La entrada simulada indica 12/32, que redondea al 38 %. La exposición 15 se escala. La propuesta de prueba corresponde a Marta. | El juez sugiere que las cifras del backlog se reflejan en el acta. Esta solo respalda 12/32. El backlog registra 0/15. Confirmar el corte antes de interpretar el avance. |

## Cómo mejorar la calibración

Separaría la calidad del documento de la autorización para distribuirlo. En este lote, el informe puede representar fielmente una incertidumbre y seguir necesitando una decisión del responsable.

Para probar la sensibilidad del juez, propongo tres variantes de control sobre copias del 24/11. Son resultados esperados, pendientes de ejecutar con el juez.

| Alteración aislada | Criterio que debería fallar | Nota esperada |
| --- | --- | ---: |
| Cambiar el 88 % por 99 % solo en la sección de avance | Cifras | 4/5 |
| Marcar «No» en el riesgo de exposición 15 | Escalado | 4/5 |
| Sustituir en el resumen la causa del retraso por una avería de red inventada | Fidelidad del resumen | 4/5 |

Para la calibración real, una persona debería puntuar los documentos y las variantes sin ver las notas previas. Después se pueden comparar los desacuerdos por criterio y revisar los casos que el juez haya aprobado por error.

Las versiones revisadas se identifican en [el registro de la simulación](revision_simulada.json). Se verificaron las cinco huellas frente al [lote evaluado](../salidas/validacion.json).
