# Informe de la práctica 7 — PMO Copilot

**Equipo 3 · R3 · 11 de diciembre de 2026**

En esta práctica conectamos el buscador del PMO Copilot con una ingesta incremental y medimos qué tal
responde el RAG con preguntas del proyecto. También dejamos la clasificación de los ocho casos y la
ficha del patrón para la revisión intermedia.

## Índice y evaluación

El índice reúne 17 documentos: la documentación general de Atlántica, las cuatro actas de seguimiento
de Faro 2.0 y el informe de estado. Antes de indexar se sanea el contenido de las actas. La búsqueda
conserva la configuración que mejor resultado dio en la sesión 6: BM25 y embeddings con `embeddinggemma`,
fusionados con RRF (`k=10`), fragmentos de hasta 500 caracteres y el código del documento en el título.
Cuando una pregunta incluye una fecha de reunión, se aplica el filtro correspondiente.

La ingesta guarda una huella por documento y también registra el modelo y la versión de la estrategia.
Al repetirla no vuelve a calcular embeddings para lo que no ha cambiado. Probamos además una reconstrucción
completa y una ejecución incremental posterior: la primera indexó 106 fragmentos y la segunda detectó
17 documentos sin cambios y no indexó ninguno.

Evaluamos 23 preguntas: 18 tienen fuente esperada y cinco no la tienen. La ejecución usó
`granite4:micro` y `embeddinggemma` en el servicio local, recuperando cuatro fragmentos por pregunta.
Los resultados fueron:

| Métrica | Resultado | Umbral | Cumple |
| --- | ---: | ---: | --- |
| Fuente correcta entre los cuatro primeros | 0,944 | 0,85 | Sí |
| Abstención sin fuente | 1,000 | 1,00 | Sí |
| Cita correcta | 0,500 | 0,80 | No |
| Cobertura de términos esperados | 0,768 | 0,50 | Sí |

El punto pendiente es la cita: fallaron R-02, R-06, R-09, R-10, R-11, R-13, R-14, R-15 y R-20. En
varias respuestas el dato era correcto, pero faltó `[n]`. En R-11 el modelo se abstuvo pese a que la
metodología estaba entre los fragmentos. R-13 devolvió los 30 de 34 puntos del cierre, aunque sin citar
el acta que apareció tercera. En R-09 no recuperó entre los cuatro primeros el acta que explica el
certificado; la abstención fue prudente, pero no resolvió la pregunta.

La siguiente mejora es validar las citas contra los fragmentos enviados al modelo y pedir una corrección
si faltan o no corresponden. Para R-13 hay que aplicar la regla de fuente de verdad y validar la fecha
del dato. Para R-09 probaremos la deduplicación por documento —el docente midió Hit@3 de 1,0 con esa
variante— y una reformulación antes de cambiar la configuración ganadora.
El detalle de las respuestas y las métricas está en [`resultados_rag.json`](../evals/resultados_rag.json);
el análisis y las acciones, en [`checklist_rag.md`](checklist_rag.md).

## Decisiones de diseño

La clasificación de los ocho casos está en [`clasificacion_soluciones.md`](clasificacion_soluciones.md).
La decisión general es no usar un agente cuando basta un flujo fijo: por ejemplo, el informe semanal es
un workflow; investigar un fallo intermitente sí justifica un agente con herramientas. Para PMO Copilot
planteamos un enrutador hacia workflows conocidos y un ReAct limitado a seis pasos para investigación.
Las escrituras del backlog y el envío de informes requieren aprobación humana; no forman parte de la
versión ejecutable actual, que solo consulta documentación.

La [`ficha_patron_agente.md`](ficha_patron_agente.md) desarrolla ese diseño. También preparamos
[`la presentación de la revisión intermedia`](presentacion_revision_intermedia.md), con dos preguntas
de demo y espacio para anotar la valoración del docente y de los otros equipos cuando se realice la sesión.

## Comprobaciones

Las pruebas del proyecto dieron **23 aprobadas y 3 omitidas**; las omitidas requieren activar la opción
de pruebas reales. Ejecutamos después las pruebas de búsqueda con el modelo local y pasaron las 14.
También pasaron las cinco pruebas del ejercicio 2, cuyas métricas reutiliza la evaluación de esta práctica.
Probamos en directo una pregunta con respuesta —la duración del sprint— y R-17, sin fuente —el
presupuesto de Faro 2.0—; la segunda se abstuvo correctamente. En la primera, el modelo nombró la
metodología, pero no usó el formato de cita `[n]`, en línea con el problema que refleja el checklist.

Las instrucciones para regenerar el índice y repetir la evaluación están en el
[`README del proyecto`](../README.md). La ficha, la clasificación y la presentación están listas; la
valoración de la revisión presencial queda pendiente hasta recibirla.
