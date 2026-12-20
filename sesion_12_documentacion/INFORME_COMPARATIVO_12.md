# Práctica 12 · Qué ha mejorado y qué sigue fallando

**18 de diciembre de 2026 · DevAssist, InfraPilot y PMO Copilot**

La principal mejora es que ahora se puede seguir un dato desde la entrada hasta el informe guardado y revisar por qué se bloqueó. El siguiente paso es comprobar si el texto cuenta lo mismo que las tablas. **El juez puntuó por encima del equipo en 11 de 15 documentos y por debajo en los otros 4.** La diferencia absoluta media fue de **2,47 puntos sobre 8**.

Para PMO conviene combinar la recuperación de acciones y la verificación de versiones de [pipeline_pmo](pipeline_pmo/README.md) con los controles de historias, riesgos y calibración de [la solución R3](../soluciones_profesor/sesion_12/practica/e3_pmo_copilot/docs/informe_validacion.md). Las dos versiones tienen limitaciones distintas.

## 1. Del ejercicio individual a la entrega por equipos

| Aspecto | [Ejercicios iniciales](ANALISIS_12.md) | [Soluciones de los tres equipos](../soluciones_profesor/sesion_12/practica/INFORME_PRACTICA_12.md) | Mejora observable |
| --- | --- | --- | --- |
| Entradas | El generador partía de datos escritos a mano. | Cada equipo procesa cinco entradas con herramientas de su reto. | Se pueden localizar discrepancias entre la entrada y el resultado. |
| Documento evaluado | El validador generaba un resumen nuevo. | Se conservan el Markdown, metadatos y resultados por documento. | Se puede revisar el caso concreto que falló. |
| Extracción | Se aceptaban el 31 de febrero y coincidencias parciales de nombres. | El [núcleo común](../soluciones_profesor/sesion_12/practica/nucleo.py) incorpora validación de calendario y detección de nombres ambiguos. | Se reducen falsos positivos. Una acción omitida aún puede pasar inadvertida. |
| Validación | Cuatro reglas aceptaron 130 de 34 puntos, un 99 % incorrecto y una sola celda verde. | Hay cinco o seis reglas específicas por reto y pruebas con documentos alterados. | Se comprueban campos propios del documento y su coherencia con la entrada. |
| Juez | Una nota de 4/5 y un booleano, sin comparación humana. | Cuatro criterios de 0 a 2, suma en Python y notas del equipo por caso. | Se puede medir el desacuerdo y bloquear un criterio con cero aunque el juez apruebe. |

## 2. Resultados y mejoras por equipo

Las notas proceden de las tablas de calibración enlazadas. Se tomaron las cinco filas de documentos de cada equipo, sin contar de nuevo los ejemplos de errores. La diferencia absoluta es la media de los valores absolutos de juez menos equipo.

| Equipo | Reglas por documento | Juez /8 | Equipo /8 | Diferencia absoluta /8 | Juez por encima | Juez por debajo |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [DevAssist](../soluciones_profesor/sesion_12/practica/e1_devassist/docs/informe_validacion.md) | 5 | 5,4 | 6,2 | 2,4 | 3 | 2 |
| [InfraPilot](../soluciones_profesor/sesion_12/practica/e2_infrapilot/docs/informe_validacion.md) | 5 | 5,6 | 6,4 | 2,4 | 3 | 2 |
| [PMO Copilot](../soluciones_profesor/sesion_12/practica/e3_pmo_copilot/docs/informe_validacion.md) | 6 | 7,6 | 5,0 | 2,6 | 5 | 0 |
| **Conjunto** | **80 controles previstos** | **6,20** | **5,87** | **2,47** | **11** | **4** |

La diferencia de las medias globales es de solo 0,33 puntos porque los errores en direcciones opuestas se compensan. En PMO el juez fue más favorable en los cinco casos. El ejemplo más claro es PMO-05, con 8/8 frente a 4/8 pese a que el resumen situaba en plazo un piloto marcado en riesgo.

**DevAssist.** Las tablas de incumplimientos y pruebas se calculan con herramientas. El caso limpio DEV-04 permite descubrir recomendaciones innecesarias. En DEV-03 el modelo escribió 10 incumplimientos cuando había 11 y recomendó un manejo genérico de excepciones. Conviene insertar los recuentos por código y exigir que cada recomendación cite una regla detectada.

**InfraPilot.** El sistema bloquea Terraform cuando la petición incumple los requisitos. En INF-04 se corrigió la normalización del tipo de nodo y se acotó la comprobación de la congelación a la ventana de despliegue. Así se evita confundir las fechas administrativas del 5 y 7 de enero con el despliegue del 12. El informe conserva el fallo de la ejecución original. En INF-06 el juez dio 0/8 frente a 6/8 del equipo. La rúbrica debería premiar un bloqueo correctamente explicado.

**PMO Copilot.** R3 añade alcance al semáforo, plan y responsable por riesgo, comprobación de fechas en prosa y criterios Gherkin. Sigue siendo posible aprobar la forma de una historia cuyo objetivo se ha apartado del acta. La comparación siguiente permite distinguir ese problema de una pérdida en la extracción.

## 3. Comparación de las dos implementaciones de PMO

Se comparan las cuatro reuniones de noviembre compartidas. Se cuentan propuestas generadas, sin asumir que una propuesta equivale a una historia lista para el sprint.

| Acta | R3 por equipos | Pipeline independiente | Lectura |
| --- | ---: | ---: | --- |
| 03/11 | 3 | [3](pipeline_pmo/salidas/2026-11-03.md) | Coinciden en volumen. R3 documenta una herramienta inventada en una historia. |
| 10/11 | 0 | [3](pipeline_pmo/salidas/2026-11-10.md) | La versión independiente recupera la seguridad del portal, la caché y los criterios del informe. Señala que el día 17 no era lunes y deja el avance sin confirmar. R3 muestra 0/34 sin constancia expresa de cero puntos completados. |
| 17/11 | 3 | [3](pipeline_pmo/salidas/2026-11-17.md) | Ambas reflejan 18/34. R3 incorpora el informe del viernes. La independiente deja sin dato los indicadores que el acta no cuantifica. |
| 24/11 | 3 | [4](pipeline_pmo/salidas/2026-11-24.md) | La independiente incluye la fusión de duplicados de Andrés y avisa de que FARO-145 carece de estimación. Separa 30/34 del acta y 3/18 del backlog sin fecha. |
| **Total comparable** | **9** | **13** | **Cuatro propuestas adicionales en las dos actas redactadas en prosa.** |

El quinto caso tiene entradas diferentes. R3 utiliza un [acta de continuidad](../soluciones_profesor/sesion_12/practica/e3_pmo_copilot/documental/entradas/acta_12_01.md) con 16/32 puntos. La [simulación independiente](pipeline_pmo/simulacion.md) contiene 12/32. Mezclarlas distorsionaría la comparación.

**Qué explica la diferencia.** La versión independiente usa patrones y un catálogo editorial específico para Faro. Su ventaja en estas cuatro reuniones no demuestra que generalice a actas nuevas. Además, el 24 de noviembre conserva el ámbar del informe anterior y lo identifica como histórico. R3 calcula rojo. Para dirección deberían mostrarse por separado el último estado publicado y el actual, con la evidencia de que el hito es crítico.

**Qué significan los resultados de validación.** En la ejecución registrada de los tres equipos, los 15 resúmenes incumplieron las tres líneas. En la independiente, Python completa dos líneas y controla la frase generada. Sus [40 controles pasaron](pipeline_pmo/docs/informe_validacion.md), pero varios comparan el documento con una reconstrucción hecha por el mismo código. No detectan necesariamente un error compartido. El juez independiente dio 5/5 en los cinco casos y faltan notas humanas. Su escala y rúbrica difieren de las de R3. Los dos procesos mantienen todos los documentos en revisión.

## 4. Mejoras recomendadas por prioridad

| Prioridad | Cambio | Cómo comprobarlo |
| --- | --- | --- |
| 1 | Construir las tres líneas por código y reservar al modelo una frase limitada a hechos con fuente. | Repetir los 15 casos. Medir por separado fallos de formato y contradicciones. Bloquear una fecha o cifra alterada. |
| 2 | Contrastar cada acción del acta con una propuesta o una exclusión justificada. | Recuperar las cuatro acciones del 24/11 con responsable y plazo. Probar también un acta inédita sin adaptar el catálogo. |
| 3 | Separar hechos actuales, datos históricos y propuestas. | Sin evidencia, mostrar «sin dato». No convertirlo en cero, verde o un responsable confirmado. Mantener visible toda discrepancia entre cortes. |
| 4 | Evaluar la calidad del informe por separado del objeto evaluado. | Usar DEV-04, INF-06 y PMO-05 como casos de control. Comparar otro juez sobre los mismos archivos y con la misma rúbrica antes de elegirlo. |
| 5 | Vincular la revisión humana a la versión exacta del documento. | Guardar la huella junto a cada nota e invalidarla si cambia el documento. Revisar todas las alertas y una muestra del 20 % del resto. |

## 5. Alcance de la comprobación

Se ejecutaron **63 pruebas con éxito** y se verificaron las huellas de los cinco informes independientes, sus fuentes y el texto recibido por el juez. Las puntuaciones de los equipos se recalcularon a partir de sus informes guardados. Se conservaron las generaciones originales y las valoraciones atribuidas a los equipos. No se realizó una nueva evaluación humana ni una segunda ejecución de inferencia.

Desde la raíz del repositorio se pueden repetir las verificaciones en PowerShell.

```powershell
$dir = Join-Path $env:TEMP ([guid]::NewGuid().ToString('N'))
python -m pytest sesion_12_documentacion -o addopts="" -q --basetemp=$dir
python sesion_12_documentacion/pipeline_pmo/documental/verificar.py
```
