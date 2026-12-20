# Speech · Práctica 12 · PMO Copilot (máximo 9 minutos)

Presentación: `docs/presentacion_practica_12.pptx` (9 diapositivas). El mismo texto está en las notas del orador de
cada diapositiva. Son unas 920 palabras: a ritmo de exposición (unas 110–130 por minuto) salen entre 7 y 8,5 minutos,
lo que deja margen para los cambios de ponente sin pasar de 9.

**▶ = pasar a la siguiente diapositiva.** Quien habla pasa la diapositiva en el momento marcado.

| Tramo | Ponente | Diapositivas |
| --- | --- | --- |
| 0:00–1:50 | Raúl | 1 · Portada · 2 · De las actas al informe que pide la metodología |
| 1:50–4:10 | Adrián | 3 · Cinco pasos · 4 · Cada dato lleva su cita |
| 4:10–6:20 | Jorge | 5 · Diez comprobaciones · 6 · Ninguna historia inventada |
| 6:20–9:00 | Manuel | 7 · Calibración del juez · 8 · Una cita real no garantiza un uso correcto · 9 · Política de revisión |

---

## Raúl (0:00–1:50)

**Diapositiva 1 · Portada** *(0:00–0:35)*

Buenos días. Somos el equipo 3 y trabajamos en PMO Copilot. En la práctica 12 nuestro asistente ha pasado de responder
preguntas a redactar documentos: el informe de estado semanal de Faro 2.0, a partir de las actas y el backlog. Yo os
cuento el reto; Adrián, cómo funciona el pipeline y la trazabilidad; Jorge, la validación; y Manuel, la calibración del
juez y la política de revisión.

**▶ Diapositiva 2 · De las actas al informe que pide la metodología** *(0:35–1:50)*

El reto R3 pide esto: entran las actas de la semana y el backlog, y sale un informe de estado con historias propuestas a
partir de las acciones. El informe no es de formato libre: sigue la metodología de proyectos de Atlántica, la
ATL-PMO-009, con resumen, semáforo, avance, hitos, riesgos y decisiones para dirección. Le añadimos dos apartados: las
historias propuestas y la trazabilidad.

Seguimos el reparto de la sesión: la estructura y las cifras las pone el código; el modelo solo extrae y redacta. Así, el
modelo nunca calcula una exposición de riesgo ni decide un semáforo. Lo probamos con cinco entradas: las cuatro actas de
noviembre y un cierre del sprint 22 que junta dos actas y el informe del 20 de noviembre.

*(Pasa la palabra a Adrián.)*

## Adrián (1:50–4:10)

**▶ Diapositiva 3 · Cinco pasos: el modelo redacta, el código decide** *(1:50–3:05)*

El pipeline tiene cinco pasos. Primero lee las fuentes y quita las líneas con datos de salud antes de mandar nada al
modelo. Segundo, la extracción: las acciones de las tablas, los riesgos con probabilidad e impacto y las decisiones para
dirección se sacan con código; el modelo extrae hechos, redacta el resumen y propone historias, siempre con salida
estructurada en Pydantic. Tercero, cada cita se comprueba contra la fuente: si falla, se reintenta, y si el resumen sigue
sin respaldo se sustituye por citas literales con un aviso. Cuarto, el código monta el informe: fechas normalizadas,
avance, exposición y escalado con la herramienta del proyecto. Y quinto, la validación, que os contará Jorge. Todo se
guarda en salidas con la huella del prompt y el modelo.

**▶ Diapositiva 4 · Cada dato lleva su cita, y la cita se comprueba** *(3:05–4:10)*

Este es un fragmento real del informe del 17 de noviembre. El riesgo del plazo del piloto tiene probabilidad cuatro e
impacto cuatro: exposición dieciséis, así que se escala. Esas cifras no las escribe el modelo: el código las lee de la
línea 25 del acta y calcula la exposición. Y al lado va la cita, con fichero, línea y texto literal.

En los cinco informes hay cincuenta citas, y las cincuenta se comprueban automáticamente en su fuente. Cuando un dato no
está, el informe pone «No consta» en vez de inferirlo, por ejemplo el semáforo de coste. Y cada documento lleva la
huella del prompt y el modelo usado.

*(Pasa la palabra a Jorge.)*

## Jorge (4:10–6:20)

**▶ Diapositiva 5 · Diez comprobaciones en cinco documentos: 50 de 50** *(4:10–5:15)*

La validación tiene dos capas. La primera son diez comprobaciones deterministas, específicas de nuestro documento: que
estén los apartados normativos en orden, que el resumen tenga tres líneas con cifras que aparezcan en su cita, que todas
las citas existan, que el avance cuadre, que las historias cumplan la definición de preparado y tengan criterios
Gherkin, que los riesgos estén bien calculados y que no se publiquen datos de salud. Las diez pasan en los cinco
documentos: cincuenta de cincuenta.

La segunda capa es un juez LLM con una rúbrica de cinco criterios, un punto cada uno. Solo da el documento por bueno con
un cuatro o más y sin errores de cifras, citas, privacidad ni DoR.

**▶ Diapositiva 6 · Ninguna historia inventada llega al informe** *(5:15–6:20)*

Y las historias propuestas. El modelo propuso varias, pero en los cinco casos ninguna superó los filtros, y creemos que
es lo correcto. Para aceptar una historia exigimos el formato «Como, quiero, para», dos criterios Gherkin, una
estimación de la serie permitida, que no cambie el alcance de la acción y que pase la herramienta de preparación del
backlog. Por ejemplo, de acciones como repriorizar el backlog o planificar pruebas de carga, el modelo sacó un aviso de
llegada del camión: eso no lo dice el acta. Se descarta y el motivo aparece en el informe. Las veintitrés pruebas del
pipeline, con un LLM falso, cubren estos filtros.

*(Pasa la palabra a Manuel.)*

## Manuel (6:20–9:00)

**▶ Diapositiva 7 · El juez puso 4/5 a todo; la revisión, no** *(6:20–7:20)*

Para calibrar el juez revisamos los cinco informes con la misma rúbrica. Lo decimos claro: esa revisión se hizo asistida
por IA, según la indicación del profesor, y así consta en el informe. El juez puso un cuatro a todo. La revisión coincide
en dos documentos, pero en los otros tres baja a dos, dos y uno. Además, el juez se contradice: en cuatro casos dice «no
cumple» aunque sus propios motivos dicen que se cumplen los criterios. Conclusión: este juez, con granite4 micro, no
distingue un informe bueno de uno malo. Sirve como señal, no como aprobación.

**▶ Diapositiva 8 · Una cita real no garantiza un uso correcto** *(7:20–8:15)*

¿Qué se le escapó a todo el sistema? El caso más claro es el cierre del sprint: el resumen dice dieciocho de treinta y
cuatro puntos, la cifra de mitad de sprint, mientras el apartado de avance dice treinta de treinta y cuatro. La cita es
real, así que los checks pasan. Pasa lo mismo con una escalada atribuida al proveedor cuando la hizo Lucía, con una
reunión ya celebrada presentada como hito próximo, y con la falta del plan de respuesta de los riesgos que exige la
metodología. Las citas prueban que el texto existe, no que se use bien.

**▶ Diapositiva 9 · Política de revisión humana** *(8:15–9:00)*

De ahí nuestra política. Una persona revisa siempre los riesgos, las decisiones de dirección y cualquier historia nueva.
Durante el piloto, el cien por cien de los informes; después, una muestra aleatoria del veinte por ciento. Y cualquier
documento con un fallo, un aviso o desacuerdo entre juez y equipo se revisa siempre. El pipeline prepara el borrador;
quien lo aprueba es una persona. Gracias.

---

## Para las preguntas (no se lee)

- **¿Por qué granite4:micro y no qwen3:8b?** Los documentos se generaron con el modelo local, que todo el equipo puede
  ejecutar en su equipo. Repetir la muestra con qwen3:8b es la siguiente mejora, sobre todo para el juez.
- **¿Por qué ninguna historia?** Las acciones de la muestra son de gestión (repriorizar, planificar pruebas, actualizar el
  plan), no cambios de producto; preferimos no proponer a inventar alcance.
- **¿Cómo arreglaríais el 18 de 34?** Una comprobación más: las cifras del resumen deben coincidir con las del apartado
  de avance, tomadas de la fuente más reciente del periodo.
