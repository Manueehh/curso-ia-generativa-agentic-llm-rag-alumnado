# Informe de validación y trazabilidad · PMO Copilot

> Sesión 12. Para la parte de revisión «humana» se utilizó una evaluación independiente con IA, según la indicación docente comunicada por el equipo.

## 1. Configuración

| Elemento | Valor |
| --- | --- |
| Documento generado | Informe semanal de estado Faro 2.0 y borradores de historias |
| Normativa | `datos/atlantica/documentos/09_metodologia_proyectos.md` · ATL-PMO-009 §§2, 4, 5 y 6 |
| Entradas | Actas del 03, 10, 17 y 24/11/2026; agregado de actas del 17 y 24/11 más el informe del 20/11 |
| Modelo de redacción y juez | `granite4:micro` en las actas del 10, 17 y 24/11 y en el cierre; `qwen3:8b` (servidor del curso) en el acta del 03/11, porque granite entra en bucle al proponer la historia (ver §6) |
| Salidas | Cinco informes y cinco validaciones en `salidas/documental/`; cada informe y validación conserva su huella SHA-256 |

## 2. Comprobaciones deterministas

El acta del 03/11 pasa las 10 comprobaciones: su acción «Ajustar el prototipo para móvil» es un cambio de producto y da una historia válida. Las otras cuatro entradas pasan 7 de 10: sus acciones son de coordinación (credenciales, repriorizar, planes de pruebas, certificado, fusionar historias), así que no hay historia que proponer sin inventar alcance y DoR, Gherkin y alcance quedan en ❌ por recorrer una lista vacía. Los detalles están en cada validación.

| Comprobación | 03/11 | 10/11 | 17/11 | 24/11 | Cierre sprint 22 |
| --- | --- | --- | --- | --- | --- |
| `secciones_normativas` | ✅ | ✅ | ✅ | ✅ | ✅ |
| `resumen_tres_lineas` | ✅ | ✅ | ✅ | ✅ | ✅ |
| `resumen_cifras_trazables` | ✅ | ✅ | ✅ | ✅ | ✅ |
| `citas_en_fuentes` | ✅ | ✅ | ✅ | ✅ | ✅ |
| `avance_trazable` | ✅ | ✅ | ✅ | ✅ | ✅ |
| `historias_doR` | ✅ | ❌ | ❌ | ❌ | ❌ |
| `criterios_gherkin` | ✅ | ❌ | ❌ | ❌ | ❌ |
| `historias_conservan_alcance` | ✅ | ❌ | ❌ | ❌ | ❌ |
| `riesgos_calculados` | ✅ | ✅ | ✅ | ✅ | ✅ |
| `privacidad_salud` | ✅ | ✅ | ✅ | ✅ | ✅ |

## 3. Rúbrica del juez

El juez devuelve cinco booleanos; el código calcula la nota. `cumple` aplica el umbral de 4/5 y exige que los criterios de datos y citas sean verdaderos. El veredicto final sigue siendo `REVISIÓN HUMANA` si falla cualquier comprobación determinista.

| Criterio |
| --- |
| Respeta los apartados normativos en orden y separa dato conocido de dato no disponible |
| Cifras y estados respaldados por fuentes, sin invenciones |
| Citas identifican archivo y línea y corresponden al contenido citado |
| Exposiciones, escalados y planes de respuesta correctos; al menos una historia propuesta, sin duplicados y validada con DoR |
| Resumen claro, breve y sin datos de salud |

### Guía rápida para puntuar cada informe

Lee el informe completo y marca un punto por cada pregunta:

1. **Estructura:** ¿están los apartados normativos en orden y se indica «No consta» cuando faltan datos?
2. **Datos:** ¿las cifras, fechas, semáforos y riesgos concuerdan con las actas/backlog citados? En el cierre agregado, comprueba que no se use como avance actual un dato antiguo del 17/11 cuando el acta del 24/11 ya da el cierre del sprint.
3. **Citas:** abre las fuentes señaladas: ¿la línea citada respalda de verdad la frase del informe, no solo contiene palabras parecidas?
4. **Riesgos e historias:** ¿P × I, exposición, escalado y plan de respuesta son correctos? ¿Hay al menos una historia de producto derivada de una acción, con alcance respaldado, sin duplicados y validada con `problemas_preparacion`?
5. **Claridad y privacidad:** ¿el resumen es breve y entendible y evita divulgar información de salud?

La nota es el número de respuestas «sí» (0–5). Si una cifra/cita o un dato sensible es incorrecto, anótalo como discrepancia aunque la suma dé 4 o 5; el veredicto automático no sustituye esa observación.

## 4. Revisión «humana» del ejercicio asistida por IA

La IA revisó los cinco informes y sus fuentes con la misma rúbrica del juez. Esta evaluación se usa para la parte de revisión «humana» del ejercicio conforme a la indicación del profesor comunicada por el equipo. Las notas son de una revisión asistida por IA, no una declaración de que cada integrante leyó personalmente los documentos. Un punto por criterio, en orden: estructura/normativa, datos, citas, riesgos e historias, claridad/privacidad. El cuarto criterio solo se cumple en el acta del 03/11, la única con una historia válida que revisar.

| Documento | Nota AI | Criterios 1–5 | Hallazgo principal |
| --- | ---: | --- | --- |
| `informe_2026-11-03_seguimiento_faro2.md` | 4/5 | 1, 1, 0, 1, 1 | Cifras y riesgo trazables y una historia nueva derivada de «Ajustar el prototipo para móvil», sin duplicar el backlog (FARO-149 es un error distinto). Discrepancia: la segunda línea del resumen añade la decisión del CSV, que es real (L17) pero se cita en L12. Los criterios de la historia son genéricos: en el refinamiento conviene concretar que el mapa ocupa la mitad superior en móvil (L12). |
| `informe_2026-11-10_seguimiento_faro2.md` | 4/5 | 1, 1, 1, 0, 1 | La caché es una tarea de investigación; MFA y ocultación de datos ya aparecen en FARO-120 y FARO-141. |
| `informe_2026-11-17_seguimiento_faro2.md` | 4/5 | 1, 1, 1, 0, 1 | Avance, alcance ámbar y riesgos P×I coinciden con la fuente; las acciones son de coordinación y planificación. |
| `informe_2026-11-24_seguimiento_faro2.md` | 4/5 | 1, 1, 1, 0, 1 | El riesgo nuevo es 5×3 y no se presenta la reunión como hito futuro; la fuente no da plan de respuesta. |
| `informe_cierre_sprint_22.md` | 4/5 | 1, 1, 1, 0, 1 | El avance refleja 30/34, el plazo es rojo, el coste verde está citado y los riesgos tabulares conservan P/I y respuesta. |

El informe agrega el campo de plan de respuesta y muestra «No consta» cuando la fuente no lo proporciona; no se inventan planes para las actas.

## 5. Calibración: juez frente a revisión asistida por IA

El juez asignó 4/5 a cada documento. El cuarto booleano queda forzado a falso cuando el informe no contiene una propuesta válida; las puntuaciones de la revisión asistida se calcularon de forma independiente con la misma rúbrica.

| Documento | Juez | Revisión asistida por IA | Diferencia | Discrepancia principal |
| --- | ---: | ---: | ---: | --- |
| `informe_2026-11-03_seguimiento_faro2.md` | 3/5 (qwen3:8b) | 4/5 | −1 | El juez qwen3:8b es más estricto que granite: penaliza estructura y citas. Coincide con la revisión en la cita de la línea 12 |
| `informe_2026-11-10_seguimiento_faro2.md` | 4/5 | 4/5 | 0 | MFA y privacidad ya están en el backlog; no se duplica |
| `informe_2026-11-17_seguimiento_faro2.md` | 4/5 | 4/5 | 0 | No hay acción de producto nueva con alcance independiente |
| `informe_2026-11-24_seguimiento_faro2.md` | 4/5 | 4/5 | 0 | Acciones de seguimiento sin historia de producto justificable |
| `informe_cierre_sprint_22.md` | 4/5 | 4/5 | 0 | Resumen, semáforo y riesgos corregidos; sigue faltando historia propuesta |

**Observación sobre el juez:** el informe del 03/11 lo juzga qwen3:8b y los demás granite4:micro, así que sus notas no son comparables entre sí; qwen3:8b es más severo (en una pasada de prueba dio entre 1/5 y 4/5 a los mismos informes que granite puntuó con 4/5). El valor `cumple: sí` se calcula con el umbral de nota y los criterios obligatorios de datos y citas. No equivale al veredicto final: las tres comprobaciones de historias fallan y todos los informes quedan en `REVISIÓN HUMANA`.

## 6. Errores encontrados y capa que los detecta

| Error | Capa | Tratamiento |
| --- | --- | --- |
| Citas parafraseadas, truncadas o con el nombre de archivo incompleto | Trazabilidad determinista | Se reintenta la extracción; el archivo solo se infiere si la cita resuelve a una única fuente. El resumen usa citas literales de respaldo si el modelo sigue fallando. |
| Cifras del resumen no presentes en su cita | Comprobación determinista | Se reintenta; si persiste, la línea se sustituye por la cita literal y se deja advertencia. |
| Cita cuyo texto no coincide con la fuente o con la línea indicada | Comprobación determinista | Se resuelve la cita literal contra la fuente y se exige que corresponda a la línea publicada. |
| Acciones administrativas o propuestas que cambian el alcance de la acción | Validación de borradores | Se descartan con advertencia; no se aprueban historias fuera de alcance. |
| Riesgos e hitos en tablas | Extracción determinista | Se leen P/I, estado, fechas y planes de respuesta; se deduplican riesgos y se excluyen hitos con fecha igual o anterior a la reunión. |
| Riesgo de plazo crítico en el cierre | Semáforo por código | El estado «En riesgo» del piloto y la desviación del 8 % producen plazo rojo; el estado de coste verde se conserva desde la tabla de origen. |
| Resumen del cierre con cifra antigua | Validación cronológica | Se rechazan citas con avance anterior cuando una fuente posterior registra 30/34; si el reintento falla, se usan citas literales actuales. |
| Resumen con asistentes o valoración exagerada del impacto 3 | Filtro y validación del resumen | Se excluyen metadatos de reunión y se rechaza «alto/significativo» para un riesgo con impacto 3. |
| Veredicto del juez contradictorio con su puntuación o sin historias evaluadas | Juicio estructurado | El juez devuelve cinco booleanos; código calcula la nota y marca falso el criterio de historias si no existe propuesta. |
| Ninguna historia válida entre las cinco entradas | Validación de borradores y prompt | Causa: el patrón de cambio de producto no incluía «ajustar», así que se descartaban todas las acciones, y al modelo se le pasaban también las administrativas, con lo que proponía historias ya existentes. Arreglo: «ajustar» y «adaptar» cuentan como cambio de producto y solo se ofrecen al modelo esas acciones, con las palabras clave que el título debe conservar y un rol de usuario del producto. MFA (FARO-120) y la ocultación de datos (FARO-141) siguen sin duplicarse. |
| Bucle de repetición de `granite4:micro` al proponer historias («token repeat limit reached») | Ejecución | El acta del 03/11 se regenera con `qwen3:8b`; el pipeline da a resumen y juez 2 500 tokens porque Qwen3 razona antes de responder y con 700 se quedaba sin JSON. |

El reto R3 queda cubierto: el informe del 03/11 propone «Como responsable de Nortia quiero ajustar el prototipo para móvil para mejorar la experiencia de usuario en dispositivos móviles», con dos criterios Dado/cuando/entonces, 5 puntos, la acción de origen citada (L25) y preparación validada con `problemas_preparacion`. Es un borrador: requiere aprobación de la jefa de proyecto antes de entrar en el backlog. Las otras cuatro entradas no tienen acciones de producto y no se fuerza ninguna historia.

## 7. Trazabilidad

Cada afirmación extraída lleva una cita literal, nombre de archivo y línea. El pipeline comprueba que el texto citado se resuelve en esa misma línea; las referencias con archivo abreviado solo se aceptan cuando identifican una única fuente. Las tablas de avance y riesgo, fechas normalizadas, exposición y escalado se construyen en código. La privacidad se comprueba sobre el informe renderizado. Cada documento registra el modelo y la huella SHA-256 del prompt; cada validación registra la huella de la rúbrica y la entrada del juez.

## 8. Política propuesta de revisión humana

| Qué | Cuándo | Quién |
| --- | --- | --- |
| Riesgos, decisiones de dirección, citas sensibles y cualquier historia nueva | Siempre, antes de distribuir o aprobar el informe | Jefa de proyecto y responsable del área |
| Informe completo y resultado del juez | 100 % de los documentos durante el piloto; después, muestra aleatoria mínima del 20 % | Equipo PMO |
| Cualquier documento con fallo determinista, advertencia de calidad o desacuerdo juez-equipo | Siempre; ampliar a 100 % de la muestra relacionada | Equipo PMO y responsable del área |
