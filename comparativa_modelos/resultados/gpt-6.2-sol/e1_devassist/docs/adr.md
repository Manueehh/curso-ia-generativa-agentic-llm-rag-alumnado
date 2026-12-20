## ADR-001 · Troceado por secciones

**Estado** — Propuesto  
**Fecha** — 2026-12-15  
**Decisores propuestos** — Equipo R1 · DevAssist

### Contexto

DevAssist necesita recuperar reglas completas y citar el apartado que respalda cada respuesta. En los 12 documentos evaluados, el troceado por secciones produjo 76 trozos, con un máximo aproximado de 1.000 caracteres. El troceado por caracteres produjo 44 trozos, con ventanas de 800 caracteres y un solape de 100.

### Opciones consideradas

| Opción | A favor | En contra | Evidencia |
| --- | --- | --- | --- |
| Trocear por secciones | Conserva los encabezados y permite mantener juntas las reglas, sus excepciones y las tablas. Facilita citar el apartado. | Genera más trozos. Una consulta que depende de varios apartados puede recuperar solo parte de la evidencia. | 76 trozos en 12 documentos. En E1-03, los tres resultados incluyeron tipos y nombres, pero omitieron importes y registro, ambos relevantes para revisar `calc`. |
| Trocear por caracteres | Produce un índice con menos trozos. El solape conserva parte del texto contiguo. | Corta tablas y apartados por la mitad. | 44 trozos en los mismos 12 documentos. Los cortes se observaron con ventanas de 800 caracteres y solape de 100. |

### Decisión

Trocear por secciones y conservar en cada trozo el archivo de origen y la ruta de encabezados. Usar los aproximadamente 1.000 caracteres como referencia y, si un apartado debe dividirse, hacerlo entre bloques completos. En revisiones de código, ampliar la recuperación por tema cuando los resultados iniciales omitan reglas pertinentes.

### Consecuencias

- **Positivas.** Las citas podrán apuntar al apartado aplicable y las tablas conservarán la relación entre encabezados y filas.
- **Negativas.** Habrá más trozos que con las ventanas de caracteres. Las revisiones que abarquen varias reglas podrán requerir búsquedas adicionales.
- **Revisión.** Repetir E1-01 a E1-05 y revisar la estrategia si siguen faltando apartados necesarios o aparecen cortes que separan una regla de su excepción.

## ADR-002 · Fuentes para RAG, contexto fijo y herramientas

**Estado** — Propuesto  
**Fecha** — 2026-12-15  
**Decisores propuestos** — Equipo R1 · DevAssist

### Contexto

La guía de estilo y la arquitectura de referencia contienen las reglas que DevAssist debe explicar y aplicar. El repositorio contiene el código cuya conducta debe revisar o comprobar. El procedimiento de cambios aporta reglas específicas cuando la consulta afecta a producción. La arquitectura exige acceder a los modelos mediante Faro-IA, usar PostgreSQL con pgvector para RAG e indicar la fuente de cada respuesta.

### Opciones consideradas

| Opción | A favor | En contra | Evidencia |
| --- | --- | --- | --- |
| Incluir los tres documentos completos en contexto fijo y consultar el código por herramienta | Mantiene todas las reglas documentales disponibles en cada consulta. | Repite contenido ajeno a la consulta y obliga a actualizar el contexto al cambiar una versión. | Los tres documentos suman unos 1.818 tokens según los tamaños facilitados. |
| Recuperar documentación por RAG, mantener instrucciones de funcionamiento en contexto fijo y consultar el repositorio por herramienta | Permite citar apartados concretos y comprobar el comportamiento del código con su versión actual. | Requiere detectar recuperaciones incompletas y distinguir una regla documental de un resultado de ejecución. | E1-01 recuperó la regla monetaria y su ejemplo. E1-03 omitió reglas relevantes y E1-04 recuperó la guía de pruebas, mientras que el orden del cálculo se ve en `calc`. |

### Decisión

Indexar para RAG `04_guia_estilo_python.md` y `05_arquitectura_referencia.md`. Incorporar `08_procedimiento_gestion_cambios.md` y limitar su recuperación a consultas sobre cambios en producción. Mantener en contexto fijo el alcance de DevAssist, las instrucciones de citación y abstención y los límites de las herramientas. Usar Faro-IA y la base vectorial corporativa conforme a `05_arquitectura_referencia.md`, §4.

Leer el código actual mediante la herramienta de repositorio de solo lectura. Usar las herramientas de comprobación de estilo, ejecución aislada de pruebas y cálculo de tarifas cuando corresponda. En E1-04, citar la guía para justificar el uso de `pytest` y `calculo.py` para justificar el resultado esperado, ya que el mínimo de 45 € se aplica antes del recargo de combustible.

### Consecuencias

- **Positivas.** Las respuestas podrán citar la regla aplicable y, cuando proceda, el archivo o la ejecución que respalda el comportamiento descrito.
- **Negativas.** Las consultas que combinen documentación y código dependerán tanto de la cobertura de la recuperación como de la disponibilidad de las herramientas.
- **Revisión.** Revisar la distribución de fuentes si las consultas de producción omiten el procedimiento aplicable, las revisiones omiten reglas de estilo o las respuestas sobre tarifas divergen del código actual.

## ADR-003 · Abstención y permisos documentales

**Estado** — Propuesto  
**Fecha** — 2026-12-15  
**Decisores propuestos** — Equipo R1 · DevAssist

### Contexto

Los tres documentos facilitados están clasificados como **Interno**. El material carece de una matriz de acceso por persona o rol. Algunos resultados de la prueba de concepto mencionan documentos cuyo contenido no se facilitó. Además, `08_procedimiento_gestion_cambios.md`, §5, limita el papel de un agente de IA a preparar la solicitud de cambio y el plan de Terraform. La aplicación corresponde al pipeline tras la aprobación humana registrada.

### Opciones consideradas

| Opción | A favor | En contra | Evidencia |
| --- | --- | --- | --- |
| Usar cualquier fuente que devuelva el índice | Reduce las consultas que quedan sin respuesta y simplifica la recuperación. | Permite usar documentos sin acceso verificado y confundir la relevancia de un resultado con respaldo suficiente. | E1-04 recuperó un apartado sobre costes que no respalda el comportamiento del mínimo en `calc`. Los tres documentos facilitados llevan la clasificación **Interno**. |
| Verificar acceso y respaldo antes de responder | Restringe las respuestas a contenido autorizado y permite abstenerse solo de la parte sin respaldo. | Depende de permisos verificables y puede dejar respuestas parciales cuando falta acceso o evidencia. | `05_arquitectura_referencia.md`, §4, exige indicar la fuente. `08_procedimiento_gestion_cambios.md`, §5, fija el límite de actuación del agente. |

### Decisión

Filtrar la recuperación por permisos verificados antes de incorporar contenido al contexto. Si falta confirmación de acceso, excluir ese documento y evitar revelar su contenido o su título. Responder con citas cuando las fuentes autorizadas respalden la afirmación. Si falta evidencia, ampliar la búsqueda autorizada o consultar la herramienta pertinente. Si la carencia persiste, indicar qué parte queda sin confirmar y responder lo que sí esté respaldado.

Para consultas sobre cambios, limitarse a las actuaciones permitidas por el procedimiento. El agente puede preparar la solicitud y el plan de Terraform. La aplicación la ejecuta el pipeline tras la aprobación humana registrada.

### Consecuencias

- **Positivas.** Las respuestas tendrán respaldo trazable y respetarán los permisos de las fuentes y los límites de actuación del agente.
- **Negativas.** La falta de permisos verificables o de evidencia suficiente reducirá la cobertura de algunas respuestas.
- **Revisión.** Revisar la política cuando se disponga de una matriz de acceso o si las comprobaciones detectan divulgaciones indebidas, afirmaciones sin respaldo o abstenciones pese a existir evidencia autorizada.