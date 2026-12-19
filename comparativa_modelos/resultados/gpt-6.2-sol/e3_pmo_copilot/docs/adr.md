## ADR-001 · Troceado por secciones

**Estado** — Propuesto  
**Fecha** — 2026-12-15  
**Decisores** — Equipo R3 · PMO Copilot

### Contexto

El asistente debe recuperar actas e informes sin perder la relación entre acciones, responsables y fechas, ni entre riesgos y su valoración. En 12 documentos, el troceado por secciones genera 76 trozos de hasta unos 1.000 caracteres. El troceado por caracteres genera 44 trozos de 800 caracteres con 100 de solape y corta tablas y apartados por la mitad.

### Opciones consideradas

| Opción | A favor | En contra | Evidencia |
| --- | --- | --- | --- |
| Trocear por secciones | Conserva los encabezados y permite agrupar filas con su cabecera y texto con su apartado. | Genera más trozos. Con `k=3`, pueden recuperarse secciones de otra fecha o faltar secciones relevantes. | 76 trozos. En E3-02 no se recuperó el acta solicitada del 24/11. En E3-01 se recuperaron Acciones e Introducción del acta del 17/11. |
| Trocear por caracteres | Produce un índice con menos trozos. El solape conserva parte del texto alrededor de cada corte. | Los cortes pueden separar filas de sus cabeceras o fragmentar un apartado. | 44 trozos con ventanas de 800 caracteres y solape de 100. Se observaron cortes en tablas y apartados. |

### Decisión

Trocear por secciones e incluir el nombre del archivo, la fecha y el encabezado en cada trozo. Usar unos 1.000 caracteres como referencia y preservar las filas completas y sus cabeceras cuando sea necesario dividir una tabla. Si la consulta identifica un acta por fecha, seleccionar primero ese documento y leer las secciones necesarias. Para resumir un acta completa, recuperar el acta completa.

### Consecuencias

- **Positivas.** Cada pasaje conserva su procedencia y el contexto necesario para interpretar acciones, decisiones y riesgos.
- **Negativas.** El índice contiene más trozos y la lectura de un acta completa puede aumentar el contexto de la respuesta.
- **Revisión.** Revisar la estrategia si las pruebas siguen omitiendo secciones necesarias con el documento ya seleccionado, o si aparecen tablas o apartados cuyo tamaño dificulta la recuperación.

## ADR-002 · Fuentes por RAG, contexto fijo y herramienta

**Estado** — Propuesto  
**Fecha** — 2026-12-15  
**Decisores** — Equipo R3 · PMO Copilot

### Contexto

La metodología ATL-PMO-009 v4.2 ocupa unos 641 tokens y define las reglas que se aplican al redactar historias, evaluar riesgos y preparar informes. Las actas y los informes aportan hechos fechados. El backlog contiene registros estructurados y el encargo exige confirmación humana para sus cambios.

### Opciones consideradas

| Opción | A favor | En contra | Evidencia |
| --- | --- | --- | --- |
| Consultar todas las fuentes por RAG | Aplica un único mecanismo de consulta y recupera pasajes citables. | Una búsqueda puede omitir reglas, hechos recientes o registros concretos. Los resultados recuperados pueden reflejar estados históricos. | E3-04 recuperó el umbral de escalado y el informe del 20/11, pero omitió el riesgo de diseño del 24/11. |
| Metodología en contexto fijo, actas e informes por RAG, backlog mediante herramienta | Mantiene disponibles las reglas, permite citar hechos por fecha y consulta los elementos del backlog por identificador. | Requiere mantener la versión de la metodología y coordinar las consultas a las tres fuentes. | ATL-PMO-009 v4.2 ocupa unos 641 tokens. `backlog.json` identifica FARO-142 con 5 puntos en el sprint 23, mientras que el acta del 24/11 le atribuye los 4 puntos pendientes del sprint 22. |

### Decisión

- Incluir **ATL-PMO-009 v4.2** como contexto fijo e identificar su versión cuando se aplique una regla.
- Indexar **las actas y los informes semanales** en RAG. Citar el documento y la fecha de cada afirmación relevante. Al preparar el estado semanal o revisar riesgos abiertos, consultar también las actas posteriores al último informe disponible.
- Consultar **el backlog mediante una herramienta estructurada**. Usar `backlog.json` como fuente de lectura en la prueba de concepto y la herramienta de seguimiento corporativa para consultar los registros vigentes cuando esté integrada. Presentar los cambios propuestos por identificador y campo y ejecutarlos únicamente tras confirmación humana. Si un acta y el backlog discrepan, citar ambos valores y pedir validación antes de corregir el registro.

### Consecuencias

- **Positivas.** Las reglas metodológicas están disponibles en cada consulta y los hechos históricos y registros del backlog conservan su trazabilidad.
- **Negativas.** La metodología ocupa contexto en cada consulta y su actualización requiere sustituir la versión fija. Las consultas y los cambios del backlog dependen de la disponibilidad de la herramienta.
- **Revisión.** Revisar la asignación si deben coexistir varias versiones de la metodología, si cambia la fuente oficial del backlog o si las consultas semanales siguen omitiendo hechos posteriores al último informe.

## ADR-003 · Permisos documentales y abstención

**Estado** — Propuesto  
**Fecha** — 2026-12-15  
**Decisores** — Equipo R3 · PMO Copilot

### Contexto

ATL-PMO-009 está clasificada como interna. El acta del 10/11 recoge que la matrícula y el nombre del conductor son datos personales confidenciales y deben quedar fuera del portal. La prueba de concepto también muestra que una consulta puede recuperar documentos relacionados sin obtener el acta solicitada. El material facilitado no define una matriz de acceso para las actas, los informes y el backlog.

### Opciones consideradas

| Opción | A favor | En contra | Evidencia |
| --- | --- | --- | --- |
| Dar acceso común al corpus y responder con los pasajes recuperados | Simplifica la configuración y el flujo de consulta. | Puede exponer información a usuarios sin permiso y atribuir a un acta hechos de otra fecha. | La metodología está clasificada como interna. E3-02 recuperó acciones de los días 3 y 17 para una consulta sobre el día 24. |
| Aplicar permisos antes de recuperar y abstenerse ante evidencia insuficiente | Limita la respuesta a fuentes autorizadas y permite distinguir los hechos acreditados de los pendientes de validación. | Requiere configurar permisos y puede dar respuestas parciales cuando falta acceso o evidencia. | El acta del 10/11 identifica datos personales confidenciales. E3-02 y E3-04 muestran omisiones en la recuperación con `k=3`. |

### Decisión

Aplicar los permisos de la fuente antes de que su contenido llegue al modelo, tanto en RAG como en el contexto fijo y en la herramienta del backlog. Los trozos heredan los permisos de su documento. Cuando falte una autorización verificable, excluir el documento de la consulta. En las respuestas destinadas a tiendas, omitir la matrícula y el nombre del conductor conforme al requisito del portal.

Si la búsqueda inicial es insuficiente, consultar primero la fuente autorizada por fecha, sección o identificador. Si la evidencia sigue faltando, responder con lo acreditado, indicar qué dato queda sin confirmar y abstenerse de completar ese dato. Ante fuentes autorizadas discrepantes, citar ambas y dejar la resolución pendiente de validación.

### Consecuencias

- **Positivas.** Las respuestas y sus citas se limitan a información autorizada y respaldada por las fuentes.
- **Negativas.** La configuración exige permisos documentales verificables y algunas consultas quedarán parcialmente resueltas cuando falten fuentes accesibles.
- **Revisión.** Revisar la política cuando se apruebe una matriz de acceso, cambie la clasificación de las fuentes o las pruebas detecten divulgaciones indebidas o abstenciones pese a existir evidencia autorizada suficiente.