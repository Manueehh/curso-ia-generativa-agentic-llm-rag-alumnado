# Informe de validación y trazabilidad · PMO Copilot

> Sesión 12. Para la parte de revisión «humana» se utilizó una evaluación independiente con IA, según la indicación docente comunicada por el equipo.

## 1. Configuración

| Elemento | Valor |
| --- | --- |
| Documento generado | Informe semanal de estado Faro 2.0 y borradores de historias |
| Normativa | `datos/atlantica/documentos/09_metodologia_proyectos.md` · ATL-PMO-009 §§2, 4, 5 y 6 |
| Entradas | Actas del 03, 10, 17 y 24/11/2026; agregado de actas del 17 y 24/11 más el informe del 20/11 |
| Modelo de redacción y juez | `granite4:micro` |
| Salidas | Cinco informes y cinco validaciones en `salidas/documental/`; cada informe y validación conserva su huella SHA-256 |

## 2. Comprobaciones deterministas

Las diez comprobaciones pasaron en las cinco ejecuciones. Los resultados detallados y el número de citas están en el archivo de validación de cada caso.

| Comprobación | 03/11 | 10/11 | 17/11 | 24/11 | Cierre sprint 22 |
| --- | --- | --- | --- | --- | --- |
| `secciones_normativas` | ✅ | ✅ | ✅ | ✅ | ✅ |
| `resumen_tres_lineas` | ✅ | ✅ | ✅ | ✅ | ✅ |
| `resumen_cifras_trazables` | ✅ | ✅ | ✅ | ✅ | ✅ |
| `citas_en_fuentes` | ✅ | ✅ | ✅ | ✅ | ✅ |
| `avance_trazable` | ✅ | ✅ | ✅ | ✅ | ✅ |
| `historias_doR` | ✅ | ✅ | ✅ | ✅ | ✅ |
| `criterios_gherkin` | ✅ | ✅ | ✅ | ✅ | ✅ |
| `historias_conservan_alcance` | ✅ | ✅ | ✅ | ✅ | ✅ |
| `riesgos_calculados` | ✅ | ✅ | ✅ | ✅ | ✅ |
| `privacidad_salud` | ✅ | ✅ | ✅ | ✅ | ✅ |

## 3. Rúbrica del juez

El juez asigna un punto por criterio (0–5). `cumple` solo debe ser verdadero con nota mínima de 4 y sin errores de cifras, citas, privacidad ni DoR.

| Criterio |
| --- |
| Respeta los apartados normativos en orden y separa dato conocido de dato no disponible |
| Cifras y estados respaldados por fuentes, sin invenciones |
| Citas identifican archivo y línea y corresponden al contenido citado |
| Exposición/escalado de riesgos correctos e historias validadas con DoR |
| Resumen claro, breve y sin datos de salud |

### Guía rápida para puntuar cada informe

Lee el informe completo y marca un punto por cada pregunta:

1. **Estructura:** ¿están los apartados normativos en orden y se indica «No consta» cuando faltan datos?
2. **Datos:** ¿las cifras, fechas, semáforos y riesgos concuerdan con las actas/backlog citados? En el cierre agregado, comprueba que no se use como avance actual un dato antiguo del 17/11 cuando el acta del 24/11 ya da el cierre del sprint.
3. **Citas:** abre las fuentes señaladas: ¿la línea citada respalda de verdad la frase del informe, no solo contiene palabras parecidas?
4. **Riesgos e historias:** ¿P × I, exposición y escalado son coherentes? Si hay una historia propuesta, ¿describe una función de producto respaldada por la acción, cumple el formato/criterios DoR y no duplica el backlog? Si no hay propuestas, ¿la omisión está justificada?
5. **Claridad y privacidad:** ¿el resumen es breve y entendible y evita divulgar información de salud?

La nota es el número de respuestas «sí» (0–5). Si una cifra/cita o un dato sensible es incorrecto, anótalo como discrepancia aunque la suma dé 4 o 5; el veredicto automático no sustituye esa observación.

## 4. Revisión «humana» del ejercicio asistida por IA

La IA revisó los cinco informes y sus fuentes con la misma rúbrica del juez. Esta evaluación se usa para la parte de revisión «humana» del ejercicio conforme a la indicación del profesor comunicada por el equipo. Las notas son de una revisión asistida por IA, no una declaración de que cada integrante leyó personalmente los documentos. Un punto por criterio, en orden: estructura/normativa, datos, citas, riesgos e historias, claridad/privacidad.

| Documento | Nota AI | Criterios 1–5 | Hallazgo principal |
| --- | ---: | --- | --- |
| `informe_2026-11-03_seguimiento_faro2.md` | 4/5 | 0, 1, 1, 1, 1 | La tabla de riesgos no incluye el plan de respuesta exigido por ATL-PMO-009; los demás datos comprobados coinciden con el acta. |
| `informe_2026-11-10_seguimiento_faro2.md` | 2/5 | 0, 0, 0, 1, 1 | Atribuye al proveedor una escalada que hizo Lucía; además omite el hito de estudio de caché para el día 17 y no incluye plan de respuesta de riesgo. |
| `informe_2026-11-17_seguimiento_faro2.md` | 4/5 | 0, 1, 1, 1, 1 | El avance, el hito y los cálculos P×I coinciden con el acta; falta el plan de respuesta de los riesgos. |
| `informe_2026-11-24_seguimiento_faro2.md` | 2/5 | 0, 0, 0, 1, 1 | Llama «alto impacto» a un riesgo cuyo impacto es 3/5 y presenta la reunión del 24/11 como hito próximo; falta el plan de respuesta. |
| `informe_cierre_sprint_22.md` | 1/5 | 0, 0, 0, 0, 1 | El resumen conserva 18/34 de mitad de sprint aunque el cierre registra 30/34; omite el coste verde conocido y duplica riesgos con P/I disponibles sin reflejarlos en todas las filas. |

Estos resultados explican problemas que los diez checks actuales no detectan: coherencia temporal del resumen, atribución de acciones, integridad semántica de hitos/citas y presencia del plan de respuesta requerido en riesgos.

## 5. Calibración: juez frente a revisión asistida por IA

El juez asignó 4/5 a cada documento. Se comparan con las notas de la revisión asistida por IA, calculando la diferencia como revisión menos juez.

| Documento | Juez | Revisión asistida por IA | Diferencia | Discrepancia principal |
| --- | ---: | ---: | ---: | --- |
| `informe_2026-11-03_seguimiento_faro2.md` | 4/5 | 4/5 | 0 | Falta la columna del plan de respuesta del riesgo |
| `informe_2026-11-10_seguimiento_faro2.md` | 4/5 | 2/5 | -2 | Actor de la escalada mal atribuido y hito omitido |
| `informe_2026-11-17_seguimiento_faro2.md` | 4/5 | 4/5 | 0 | Falta la columna del plan de respuesta de los riesgos |
| `informe_2026-11-24_seguimiento_faro2.md` | 4/5 | 2/5 | -2 | Impacto descrito como alto pese a ser 3/5; hito pasado |
| `informe_cierre_sprint_22.md` | 4/5 | 1/5 | -3 | Resumen desactualizado, coste conocido omitido y riesgos incompletos/duplicados |

**Observación sobre el juez:** cuatro validaciones devuelven `cumple: no` aunque sus motivos afirman que se cumplen los cinco criterios y no hay errores críticos; el quinto devuelve `cumple: sí`. La revisión asistida por IA encontró además errores factuales y omisiones que los diez checks y varios motivos del juez no detectaron.

## 6. Errores encontrados y capa que los detecta

| Error | Capa | Tratamiento |
| --- | --- | --- |
| Citas parafraseadas, truncadas o con el nombre de archivo incompleto | Trazabilidad determinista | Se reintenta la extracción; el archivo solo se infiere si la cita resuelve a una única fuente. El resumen usa citas literales de respaldo si el modelo sigue fallando. |
| Cifras del resumen no presentes en su cita | Comprobación determinista | Se reintenta; si persiste, la línea se sustituye por la cita literal y se deja advertencia. |
| Acciones administrativas o propuestas que cambian el alcance de la acción | Validación de borradores | Se descartan con advertencia; no se aprueban historias fuera de alcance. |
| Riesgos con P/I omitidos por el modelo | Extracción determinista | Se leen P/I explícitos desde la fuente y se recalcula exposición y escalado. |
| Plan de respuesta ausente en las tablas de riesgos | Revisión normativa | El formato debe incorporar el campo, incluso cuando la fuente no lo proporciona («No consta»). |
| Resumen del cierre con cifra de mitad de sprint | Revisión de coherencia temporal | Comparar el resumen con la fuente más reciente del periodo; el resumen debe reflejar 30/34 del 24/11. |
| Actor de la escalada mal atribuido y reunión ya celebrada como hito próximo | Revisión semántica de citas | Comprobar sujeto, tiempo y significado de la fuente, no solo que exista una frase coincidente. |
| Veredictos contradictorios del juez | Comparación entre el veredicto y los motivos del propio juez | Se conserva el resultado bruto del juez y se deja pendiente de calibración humana; no se cambia a mano. |

En esta muestra no quedó ninguna historia propuesta que superara conjuntamente el filtro de cambio de producto, alcance y DoR. El pipeline las dejó fuera y mostró las propuestas descartadas; el equipo debe confirmar si las fuentes justifican una historia nueva o si los elementos ya existen en el backlog.

## 7. Trazabilidad

Cada afirmación extraída lleva una cita literal, nombre de archivo y línea. El pipeline comprueba que la cita aparece en la fuente; las referencias con archivo abreviado solo se aceptan cuando identifican una única fuente. Las tablas de avance y riesgo, fechas normalizadas, exposición y escalado se construyen en código. La privacidad se comprueba sobre el informe renderizado. Cada documento registra el modelo y la huella SHA-256 del prompt; cada validación registra la huella de la rúbrica y la entrada del juez.

## 8. Política propuesta de revisión humana

| Qué | Cuándo | Quién |
| --- | --- | --- |
| Riesgos, decisiones de dirección, citas sensibles y cualquier historia nueva | Siempre, antes de distribuir o aprobar el informe | Jefa de proyecto y responsable del área |
| Informe completo y resultado del juez | 100 % de los documentos durante el piloto; después, muestra aleatoria mínima del 20 % | Equipo PMO |
| Cualquier documento con fallo determinista, advertencia de calidad o desacuerdo juez-equipo | Siempre; ampliar a 100 % de la muestra relacionada | Equipo PMO y responsable del área |
