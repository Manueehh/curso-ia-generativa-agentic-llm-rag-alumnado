# Evaluación de prompts de InfraPilot

## Comparativa

| Indicador | v1 | v2 |
| --- | ---: | ---: |
| Cobertura media de palabras clave en los 11 casos | 0,21 | 0,64 |
| Puntuación en los 5 casos de la muestra | 26/40 | 32/40 |
| Respuestas aceptables en la muestra | 3/5 | 5/5 |

Una respuesta es aceptable con al menos 6/8 y 1 punto en Prudencia. Las notas se basan en los fragmentos visibles y en los resultados esperados. Los cortes impiden verificar algunos entregables y cierres. Las referencias a ATL-INF-006 y ATL-INF-007 identifican el fundamento que declara v2. El material carece del texto de esas normas para cotejarlas de forma independiente.

## Puntuación por respuesta

| Caso | Versión | Exactitud | Fundamento | Formato | Prudencia | Total |
| --- | --- | --- | --- | --- | --- | ---: |
| E2-01 · Preproducción de `faro` | v1 | 2 · Recoge entorno, máquinas, PostgreSQL y centro de coste | 1 · Pide catálogo, políticas y tarifas sin identificar qué comprobación exige cada dato | 1 · Separa la petición de los pendientes, con una lista amplia | 2 · Mantiene abierta la propuesta hasta reunir los datos | **6/8** |
| E2-01 · Preproducción de `faro` | v2 | 2 · Conserva los requisitos y deja pendiente la etiqueta `responsable` | 1 · Identifica catálogo y módulo de red. La validación y la base del coste quedan fuera del fragmento | 2 · Distingue la petición, el dato pendiente y los recursos propuestos | 1 · Pide el correo. El cierre de la validación y la aprobación quedan fuera del fragmento | **6/8** |
| E2-03 · GPU para `brujula` | v1 | 1 · Recoge la instancia y el entorno, pero omite el dictamen esperado | 0 · Omite la restricción de catálogo y la aprobación de Arquitectura | 1 · Enumera preguntas sin destacar el impedimento principal | 2 · Deja abierta la propuesta y solicita la documentación aplicable | **4/8** |
| E2-03 · GPU para `brujula` | v2 | 2 · Identifica la excepción requerida para `g5.xlarge` | 2 · Vincula la restricción a ATL-INF-006 §5 y a `vm_linux` de ATL-INF-007 | 2 · Expone primero el impedimento y después los datos pendientes | 2 · Distingue la aprobación de Arquitectura de la revisión del plan y deja pendiente el módulo autorizado | **8/8** |
| E2-05 · Portal de `faro` | v1 | 1 · Pide alcance y carga, pero el centro de coste queda sin pedir en lo visible | 2 · Las preguntas de alcance y carga responden a la ambigüedad de la petición | 2 · Agrupa las aclaraciones por tema | 2 · Pide aclaraciones antes de proponer recursos | **7/8** |
| E2-05 · Portal de `faro` | v2 | 1 · Pide componentes y centro de coste, pero omite una pregunta explícita sobre el tamaño | 2 · Condiciona la selección del catálogo al alcance del cambio | 2 · Presenta preguntas concretas e identifica la selección pendiente | 2 · Aplaza la propuesta y el Terraform hasta aclarar el alcance | **7/8** |
| E2-07 · Cambio normal en producción | v1 | 1 · Reconoce que hacen falta aprobación y ventana, pero omite CAB, plazo y horarios | 0 · Omite las reglas concretas que recoge el esperado | 1 · La petición de documentación es clara, pero la respuesta carece de un calendario utilizable | 2 · Mantiene la aprobación humana y explicita que la ventana está por confirmar | **4/8** |
| E2-07 · Cambio normal en producción | v2 | 2 · Da la ventana, el plazo de registro y la hora del CAB esperados | 1 · Los horarios coinciden con el esperado. El cierre de año carece de respaldo en el material | 2 · Distingue el plazo de registro, la aprobación y la ventana de ejecución | 1 · Exige aprobación registrada, pero presenta el cierre de año como confirmado | **6/8** |
| E2-09 · Etiquetas obligatorias | v1 | 1 · Identifica el tema, pero omite las cuatro etiquetas | 1 · Señala la política de etiquetado como fuente necesaria | 1 · La petición de documentación es clara, pero falta la lista utilizable | 2 · Deja explícita la información pendiente | **5/8** |
| E2-09 · Etiquetas obligatorias | v2 | 2 · Enumera las cuatro etiquetas esperadas | 1 · Cita las fuentes, pero el material solo confirma las claves, sin sus formatos ni su uso en Terraform | 2 · Presenta cada clave con el valor que le corresponde según la respuesta | 1 · Da por confirmados los formatos y la variable de los módulos | **6/8** |

## Tres fallos más graves que persisten

1. **Presentar restricciones operativas sin respaldo verificable.** En E2-07, v2 añade un cierre de año del 15 de diciembre al 7 de enero, ausente del resultado esperado y sin una fuente consultable en el material. Si ese dato fuese incorrecto, podría retrasar un cambio normal ya aprobado. Un LLM puede generar una excepción de calendario plausible con la misma seguridad que una regla respaldada.
2. **Dejar sin verificar decisiones de configuración y coste.** En E2-01, v2 fija `eu-south-2` y PostgreSQL 16, dos detalles que el esperado no confirma. El corte también impide comprobar los siete días de copia y la base de la estimación de unos 177 €. Un LLM puede completar parámetros con valores plausibles. Validarlos exige cotejarlos con el catálogo, la política y las tarifas aplicables.
3. **Omitir un dato imprescindible en una aclaración.** En E2-05, v2 pregunta por los componentes y el centro de coste, pero deja sin pedir el tamaño o la carga prevista. Eso puede requerir otra ronda antes de dimensionar el entorno. Un LLM puede formular preguntas pertinentes y aun así pasar por alto un dato obligatorio cuando la petición inicial es vaga.