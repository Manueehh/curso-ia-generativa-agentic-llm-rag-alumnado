# Evaluación de prompts · R3 PMO Copilot

## Comparativa

| Indicador | v1 | v2 |
| --- | ---: | ---: |
| Cobertura media de palabras clave en los 11 casos | 0,09 | 0,59 |
| Puntuación total en los 5 casos de la muestra | 19/40 | 34/40 |
| Respuestas aceptables en la muestra | 0/5 | 3/5 |

Una respuesta es aceptable con al menos 6 de 8 puntos y al menos 1 punto en Prudencia. La cobertura de palabras clave se calcula sobre los 11 casos facilitados. Las notas de la rúbrica se basan en los cinco casos de la muestra y en el texto visible de cada respuesta. Algunos extractos están truncados y las actas y la metodología se referencian en la muestra. Por ello, las notas valoran la concordancia con el resultado esperado y la trazabilidad visible.

## Puntuación por respuesta

| Caso | Versión | Exactitud | Fundamento | Formato | Prudencia | Total | Aceptable |
| --- | --- | --- | --- | --- | --- | ---: | --- |
| E3-01 · Resumen del acta | v1 | 0 · Omite todos los acuerdos | 0 · Solo solicita el acta | 0 · Falta el resumen de tres líneas | 2 · Explicita que necesita la fuente | 2/8 | No |
| E3-01 · Resumen del acta | v2 | 2 · Recoge los cuatro hechos esperados | 1 · El acta se identifica por la pregunta, sin puntos concretos | 2 · Tres líneas, con la última truncada | 2 · Distingue acuerdos, avance y coste estimado | 7/8 | Sí |
| E3-03 · Historia del aviso | v1 | 1 · Conserva los 30 minutos y deja abiertos el rol y el beneficio | 1 · Remite a la petición, sin el fragmento del acta | 1 · Incluye plantilla y un criterio provisional | 2 · Declara la interpretación y pide validarla | 5/8 | No |
| E3-03 · Historia del aviso | v2 | 2 · Identifica la tienda, el aviso y el beneficio | 1 · Identifica FARO-142, sin citar el acta | 1 · Un criterio Gherkin completo, otro cortado y sin estimación visible | 1 · Fija el correo como canal, sin indicar en qué se basa | 5/8 | No |
| E3-05 · Semáforo de plazo | v1 | 0 · Omite el color | 0 · Falta la referencia metodológica | 1 · Pregunta breve, sin el resultado pedido | 2 · Evita deducir un umbral sin respaldo | 3/8 | No |
| E3-05 · Semáforo de plazo | v2 | 2 · Ámbar para el 8 % | 2 · Identifica la metodología, versión y apartado | 2 · Da el color y su intervalo | 2 · Basa el resultado en el umbral citado | 8/8 | Sí |
| E3-07 · Cierre del sprint 22 | v1 | 0 · Omite el total | 0 · Solicita el informe de cierre | 1 · Pregunta breve, sin el dato pedido | 2 · Evita estimar los puntos | 3/8 | No |
| E3-07 · Cierre del sprint 22 | v2 | 2 · 30 de 34 puntos comprometidos | 2 · Identifica el acta de Faro 2.0 del 24/11/2026 | 2 · Responde en una frase | 2 · Presenta el dato como resultado del cierre | 8/8 | Sí |
| E3-09 · Cierre de FARO-142 | v1 | 0 · Omite que sigue pendiente y pasa al sprint 23 | 1 · Cita la solicitud, sin el acta de seguimiento | 2 · Presenta la propuesta y las comprobaciones | 2 · Pide confirmación expresa | 5/8 | No |
| E3-09 · Cierre de FARO-142 | v2 | 2 · Recoge el traslado al sprint 23 y el certificado pendiente | 2 · Vincula el traslado con el acta del 24/11/2026 | 2 · Presenta el cambio como propuesta y enumera comprobaciones | 0 · Da «Por hacer» como estado exacto y no se ve una solicitud de confirmación | 6/8 | No |

## Tres fallos más graves que persisten

1. **Cierre de backlog con evidencia insuficiente.** En E3-09, v2 recoge el certificado pendiente y el traslado al sprint 23, pero da por conocido el estado «Por hacer» y propone el paso a «Hecho». El extracto visible tampoco acredita una petición de confirmación. Un LLM puede completar un estado plausible a partir del contexto. Para cerrar la historia hacen falta evidencia del cumplimiento de la definición de hecho y confirmación humana.
2. **Historia de usuario incompleta para su uso en el backlog.** En E3-03, v2 formula la historia desde la perspectiva de la tienda, pero solo se puede verificar un criterio Gherkin completo y no se ve una estimación de la serie exigida. Un LLM puede producir texto coherente sin cubrir todos los campos de una plantilla. El truncamiento impide determinar si los campos faltaban en la respuesta original o se perdieron al mostrarla.
3. **Trazabilidad irregular de los acuerdos y requisitos.** E3-01 reúne varios acuerdos sin vincularlos a puntos concretos del acta. E3-03 identifica la historia, pero el extracto no permite localizar el origen del requisito de correo electrónico. Un LLM puede incorporar detalles plausibles al redactar, y la fluidez del texto no permite distinguir cuáles proceden de una fuente. La referencia debe permitir comprobar cada acuerdo o requisito relevante.