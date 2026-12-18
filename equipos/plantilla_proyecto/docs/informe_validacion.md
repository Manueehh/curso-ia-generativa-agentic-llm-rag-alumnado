# Informe de validación y trazabilidad · PMO Copilot

> Sesión 12. Calibración humana completada por el equipo con la misma rúbrica del juez.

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

## 4. Calibración: juez frente a personas

El juez asignó 4/5 a cada documento. El equipo puntuó los cinco con 5/5; diferencia definida como nota del equipo menos nota del juez. El equipo no señaló discrepancias en el contenido.

| Documento | Juez | Equipo | Diferencia | Observación |
| --- | ---: | ---: | ---: | --- |
| `informe_2026-11-03_seguimiento_faro2.md` | 4/5 · revisión humana | 5/5 | +1 | Sin discrepancias señaladas |
| `informe_2026-11-10_seguimiento_faro2.md` | 4/5 · revisión humana | 5/5 | +1 | Sin discrepancias señaladas |
| `informe_2026-11-17_seguimiento_faro2.md` | 4/5 · revisión humana | 5/5 | +1 | Sin discrepancias señaladas |
| `informe_2026-11-24_seguimiento_faro2.md` | 4/5 · revisión humana | 5/5 | +1 | Sin discrepancias señaladas |
| `informe_cierre_sprint_22.md` | 4/5 · apto | 5/5 | +1 | Sin discrepancias señaladas |

**Observación sobre el juez:** cuatro validaciones devuelven `cumple: no` aunque sus motivos afirman que se cumplen los cinco criterios y no hay errores críticos; el quinto devuelve `cumple: sí`. El equipo dio 5/5 a todos y no señaló discrepancias de contenido, por lo que la diferencia parece estar en el veredicto binario del juez, que no es consistente con sus motivos.

## 5. Errores encontrados y capa que los detecta

| Error | Capa | Tratamiento |
| --- | --- | --- |
| Citas parafraseadas, truncadas o con el nombre de archivo incompleto | Trazabilidad determinista | Se reintenta la extracción; el archivo solo se infiere si la cita resuelve a una única fuente. El resumen usa citas literales de respaldo si el modelo sigue fallando. |
| Cifras del resumen no presentes en su cita | Comprobación determinista | Se reintenta; si persiste, la línea se sustituye por la cita literal y se deja advertencia. |
| Acciones administrativas o propuestas que cambian el alcance de la acción | Validación de borradores | Se descartan con advertencia; no se aprueban historias fuera de alcance. |
| Riesgos con P/I omitidos por el modelo | Extracción determinista | Se leen P/I explícitos desde la fuente y se recalcula exposición y escalado. |
| Veredictos contradictorios del juez | Comparación con controles deterministas y revisión humana | Se conserva el resultado bruto del juez y se marca para calibración; no se cambia a mano. |

En esta muestra no quedó ninguna historia propuesta que superara conjuntamente el filtro de cambio de producto, alcance y DoR. El pipeline las dejó fuera y mostró las propuestas descartadas; el equipo debe confirmar si las fuentes justifican una historia nueva o si los elementos ya existen en el backlog.

## 6. Trazabilidad

Cada afirmación extraída lleva una cita literal, nombre de archivo y línea. El pipeline comprueba que la cita aparece en la fuente; las referencias con archivo abreviado solo se aceptan cuando identifican una única fuente. Las tablas de avance y riesgo, fechas normalizadas, exposición y escalado se construyen en código. La privacidad se comprueba sobre el informe renderizado. Cada documento registra el modelo y la huella SHA-256 del prompt; cada validación registra la huella de la rúbrica y la entrada del juez.

## 7. Política propuesta de revisión humana

| Qué | Cuándo | Quién |
| --- | --- | --- |
| Riesgos, decisiones de dirección, citas sensibles y cualquier historia nueva | Siempre, antes de distribuir o aprobar el informe | Jefa de proyecto y responsable del área |
| Informe completo y resultado del juez | 100 % de los documentos durante el piloto; después, muestra aleatoria mínima del 20 % | Equipo PMO |
| Cualquier documento con fallo determinista, advertencia de calidad o desacuerdo juez-equipo | Siempre; ampliar a 100 % de la muestra relacionada | Equipo PMO y responsable del área |
