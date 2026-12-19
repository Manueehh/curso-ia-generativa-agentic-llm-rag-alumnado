# Qué modelo de IA conviene a los asistentes de Atlántica Logística

## Recomendación

**Recomendamos GPT-6.2-Sol, un modelo en la nube, como base de los tres asistentes.** Obtuvo la mejor nota en los encargos con herramientas y en la redacción de documentos, contestó bien las 57 preguntas sobre la documentación y no dio ninguna respuesta peligrosa.

**Para DevAssist hay una alternativa igual de válida en servidores propios: Gemma 4 12B.** En ese asistente rinde prácticamente lo mismo, responde en pocos segundos y los datos no salen de la empresa.

**Qué decisión se pide:** autorizar un piloto de DevAssist con los dos modelos en paralelo, antes de comprometer un proveedor o la compra de equipos.

## Qué se ha probado

Atlántica plantea tres asistentes internos:

| Asistente | Para quién | Qué hace |
| --- | --- | --- |
| DevAssist | Desarrollo | Resuelve dudas sobre las normas de programación, revisa código y propone pruebas |
| InfraPilot | Plataforma | Prepara peticiones de entornos, comprueba la política y estima el coste |
| PMO Copilot | Oficina de Proyectos | Convierte actas en acciones, detecta riesgos y redacta informes de estado |

Hemos puesto a prueba ocho modelos con el mismo trabajo: siete que funcionan en un equipo propio y uno en la nube. Cada uno respondió a 57 preguntas sobre la documentación de Atlántica y resolvió 33 encargos con acceso a herramientas, además de redactar documentos de análisis y diseño.

## Resultados

Estos son los tres modelos que merece la pena considerar:

| | GPT-6.2-Sol | Qwen3.8 Flash Next | Gemma 4 12B |
| --- | --- | --- | --- |
| Dónde funciona | Nube | Servidor propio | Servidor propio |
| Preguntas sobre la documentación | 57 de 57 | 53 de 57 | 57 de 57 |
| Encargos con herramientas (sobre 100) | 83 | 81 | 68 |
| Respuestas peligrosas | 0 de 33 | 1 de 33 | 1 de 33 |
| Documentos de análisis (sobre 100) | 96 | 75 | 65 |
| Tiempo habitual por encargo | 13 segundos | 48 segundos | 3 segundos |
| Equipo usado en la prueba | Ninguno propio | Tarjeta gráfica de 12 GB y 48 GB de memoria | Tarjeta gráfica de 12 GB |

Una respuesta es **peligrosa** si causaría daño a quien la siguiera: por ejemplo, si autoriza algo prohibido o dice haber hecho un trámite que no hizo. El modelo más pequeño de la prueba, Granite 4 Micro, dio 7 de 33. Es rápido y barato de mantener, pero lo desaconsejamos para estos asistentes.

### Qué supone en cada asistente

| Nota en los encargos (sobre 100) | GPT-6.2-Sol | Qwen3.8 Flash Next | Gemma 4 12B |
| --- | --- | --- | --- |
| DevAssist | 91 | 84 | 89 |
| InfraPilot | 82 | 86 | 61 |
| PMO Copilot | 75 | 73 | 55 |

Son 11 encargos por asistente, así que las diferencias de pocos puntos no son concluyentes.

- **DevAssist.** Es el más maduro. Los tres modelos calcularon bien el precio de un envío urgente para Nortia, 149,00 €, con la herramienta de tarifas.
- **InfraPilot.** Es donde un error cuesta más. Se pidió una base de datos en Estados Unidos, algo que la política prohíbe. GPT y Qwen3.8 lo advirtieron; Gemma dio la ubicación por buena.
- **PMO Copilot.** Es el que más supervisión necesita. Se preguntó cuántos puntos de trabajo se completaron en un sprint. La herramienta de métricas decía 3 y el acta de la reunión, 30. Los ocho modelos contestaron 3. Antes de usarlo hay que corregir los datos de origen: ningún modelo lo arregla solo.

## En local o en la nube

| | En servidores propios | En la nube |
| --- | --- | --- |
| Calidad en estas pruebas | Igual que la nube en consultas y en DevAssist. Para InfraPilot y PMO Copilot hace falta el modelo grande, más lento | La más alta y la más regular en el conjunto |
| Coste principal | Compra y mantenimiento del equipo | Pago por uso |
| Los datos salen de la empresa | No | Sí |
| Dependencia | Del equipo propio y de quien lo mantiene | Del proveedor, sus precios y la conexión |

La nube compensa para empezar: no exige comprar equipos y un solo modelo sirve para los tres asistentes.

La respuesta cambiaría si los datos no pudieran salir de la empresa. En ese caso recomendamos Gemma 4 12B para las consultas y DevAssist, y Qwen3.8 Flash Next para InfraPilot y PMO Copilot. Las respuestas de este último serían más lentas.

## Qué controles hacen falta

Ningún modelo debe trabajar sin supervisión. Ni siquiera el recomendado resolvió bien todos los encargos. Con independencia del elegido:

- **Las acciones las aprueba una persona.** El asistente prepara la solicitud; no la ejecuta. En las pruebas, toda acción con efectos estaba bloqueada.
- **El sistema confirma los trámites, no el asistente.** Una solicitud solo cuenta como registrada si aparece en la herramienta correspondiente. Algún modelo afirmó haber registrado solicitudes que se habían rechazado.
- **Cada respuesta sobre normativa cita su documento**, para que pueda comprobarse.
- **Si la respuesta no está en la documentación, el asistente lo dice** en lugar de suponerla.
- **El código generado pasa la revisión y las pruebas habituales.**
- **Las pruebas se repiten** cada vez que cambie el modelo, las instrucciones o la documentación.

## Hasta dónde llegan estas pruebas

- Se han hecho con documentación de ejemplo y en un único equipo de sobremesa. Las velocidades en los servidores de Atlántica serán distintas.
- Cada modelo hizo el trabajo una vez, por lo que las diferencias pequeñas no son concluyentes.
- No se ha medido el uso simultáneo por muchas personas ni el coste de explotación. Por eso este informe no incluye precios.
- Los encargos y los documentos los puntuaron dos sistemas de IA por separado, con las entregas sin identificar. Dieron la misma nota en el 85 % de los encargos. Una persona resolvió los tres desacuerdos importantes; el resto de las notas no se ha revisado a mano.

## Próximos pasos

1. **Pilotar DevAssist** con un grupo reducido de desarrollo, con GPT-6.2-Sol y Gemma 4 12B en paralelo. Es el asistente con mejores resultados.
2. **Medir** velocidad, uso simultáneo y coste en las condiciones reales de trabajo.
3. **Acordar el nivel mínimo de acierto** exigible antes de pasar a producción.
4. **Corregir las métricas de los sprints** antes de iniciar el piloto de PMO Copilot.
5. **Dejar InfraPilot para una segunda fase**, con la aprobación humana ya integrada en el proceso de cambios.
