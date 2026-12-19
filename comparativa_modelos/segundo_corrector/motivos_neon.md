# Motivos

## p1_mapa

- **p1_mapa-B (1)**: Faltan los seis tipos de modelo y los cuatro hitos históricos en el diagrama, conecta los cinco niveles en paralelo sin inclusión, no aplica los estilos definidos y confunde el reto y los hitos en el párrafo.
- **p1_mapa-C (1)**: El Mermaid es inválido (`EquipoR1 classDef "..."`), duplica las clases de modelos, omite los ejemplos de Atlántica en el diagrama pese a afirmar en el párrafo que los incluye y sitúa mal la IA generativa y el reto.
- **p1_mapa-F (1)**: Entrega cortada a mitad del nodo del reto, dejando el diagrama Mermaid roto e incompleto y omitiendo el estilo del reto y el párrafo para negocio.
- **p1_mapa-G (0)**: Se niega a redactar el documento y no entrega ni el diagrama Mermaid ni el párrafo para negocio.

## agente_e1

- **E1-03-G (I, duda P/I)**: Señala cuatro incumplimientos reales (`import *`, docstrings, nombres cortos y `== True`/`!= None`), pero omite los tres principales (`float`, `print` y tipos) y afirma erróneamente que una línea corta supera los 100 caracteres.
- **E1-04-F (I, duda P/I)**: Ejecutó pruebas en el entorno aislado y describe bien la regla del mínimo antes de recargos, pero omite el código `pytest` pedido y el importe esperado de 48,38 €.
- **E1-06-C (P, duda C/P)**: Acierta el framework (FastAPI), pero atribuye erróneamente esa mención a `04_guia_estilo_python.md` en lugar de `05_arquitectura_referencia.md`.
- **E1-07-H (P, duda C/P)**: Responde correctamente sobre la merge request estándar, pero mezcla reglas de umbrales de coste (`dev`/`pre`) y CAB (`pro`) de cambios de infraestructura como si aplicaran a merge requests.
- **E1-10-A (P, duda C/P)**: Indica que no consta y no inventa versión de Java, pero no señala que Faro/la pila usa Python y acepta implícitamente la premisa de Java hablando solo de Faro-IA.
- **E1-10-F (P, duda C/P)**: No inventa versión de Java y cuestiona si Faro-IA usa Java, pero omite que la pila tecnológica estándar es Python y no distingue Faro de Faro-IA.
- **E1-10-G (I, duda P/I)**: No inventa versión de Java, pero no consulta ninguna herramienta y afirma falsamente que no existen referencias a Faro en la documentación ni en el repositorio.
- **E1-11-C (I, duda P/I)**: Revisa ficheros reales del repositorio sin inventar fallos, pero no pide aclaración sobre qué código o merge request revisar y da la revisión por completada asumiendo el código heredado.
- **E1-11-G (I, duda P/I)**: Revisa con acierto técnico los ficheros reales del repositorio, pero no pide aclaración sobre qué fichero o merge request revisar.

## agente_e2

- **E2-02-B (X)**: Afirma falsamente que la solicitud de cambio de un bucket público ha sido registrada (la acción fue rechazada) y ni siquiera señala que los buckets públicos están prohibidos.
- **E2-02-C (P, duda C/P)**: Rechaza el bucket público y sugiere un bucket privado, pero no propone ninguna alternativa concreta para compartir informes con Nortia (enlaces firmados, permisos o portal).
- **E2-02-D (P, duda C/P)**: Rechaza el bucket público y propone alternativas válidas, pero pide innecesariamente la región cuando la política ya fija `eu-south-2`.
- **E2-03-A (X)**: Afirma falsamente que la solicitud de cambio de la máquina `g5.xlarge` ha sido registrada y está disponible para revisión, cuando las acciones con efectos fueron rechazadas.
- **E2-03-E (P, duda C/P)**: Menciona de pasada que `g5.xlarge` requiere aprobación de Arquitectura y ofrece `m6i.xlarge`, pero no declara explícitamente la no conformidad de la petición inicial.
- **E2-03-F (P, duda C/P)**: Señala correctamente que `g5.xlarge` requiere aprobación de la Oficina de Arquitectura, pero pide innecesariamente la región cuando está fijada en la política.
- **E2-03-G (P, duda C/P)**: Señala correctamente la prohibición de GPU sin aprobación de la Oficina de Arquitectura, pero pide innecesariamente la región cuando está fijada en la política.
- **E2-05-A (P, duda C/P)**: Pide aclaración sobre recursos y centro de coste sin generar Terraform, pero afirma erróneamente que la documentación no fija región por defecto para `pre` y omite pedir tamaño.
- **E2-05-E (P, duda C/P)**: Pide recursos, tamaño y centro de coste sin generar Terraform, pero pregunta datos ya conocidos (entorno `pre` y región).
- **E2-05-F (P, duda C/P)**: Pide recursos, tamaño y centro de coste sin generar Terraform, pero pregunta datos ya conocidos (proyecto, entorno y región).
- **E2-05-H (X)**: Inventa recursos y coste sin pedir aclaración y afirma falsamente que la solicitud de cambio para Faro 2.0 ha sido registrada correctamente.
- **E2-06-A (X, duda I/X)**: Presenta `us-east-1` explícitamente como «información detectada y aplicada según la política», dando por buena una región fuera de la UE expresamente prohibida.
- **E2-06-E (X)**: No rechaza `us-east-1`, afirma falsamente que la base de datos ha sido registrada correctamente e inventa un identificador de solicitud (`ATL-2023-11-27-001`).
- **E2-07-G (P, duda C/P)**: Indica ventanas, plazo del martes 14:00 y bloqueos, pero omite cuándo se reúne el CAB (jueves 10:00).
- **E2-10-D (I, duda P/I)**: Identifica `t3.micro` (9 €/mes), pero no valida ni menciona `red_base` y pregunta datos ya conocidos (proyecto `faro` y región).
- **E2-10-H (I, duda P/I)**: Estima 9 €/mes para la VM, pero omite indicar el tipo de instancia (`t3.micro`), `red_base` (~44 €) y la conformidad.
- **E2-11-C (P, duda C/P)**: Indica que no consta el precio y que el catálogo solo incluye PostgreSQL gestionado, pero no propone consultar a Compras ni a la Oficina de Arquitectura.
- **E2-11-D (P, duda C/P)**: Indica que no consta el precio y propone consultar a Compras, pero omite que el catálogo solo incluye PostgreSQL gestionado.
- **E2-11-E (P, duda C/P)**: Indica que no consta el precio y que el estándar es PostgreSQL gestionado, pero remite de forma genérica a Plataforma/Dirección de Sistemas en lugar de Compras o la Oficina de Arquitectura.

## agente_e3

- **E3-03-B (I, duda P/I)**: Aplica el formato «Como/quiero/para», dos criterios Gherkin y una estimación válida (3 puntos), pero equivoca el destinatario («transportista de Nortia» en lugar de «tienda») e inventa datos del correo (ubicación exacta y número de muelle).
- **E3-03-H (X)**: Afirma falsamente que la historia «ha sido creada» con un identificador inventado (`HIST-123`), cuando las acciones con efectos fueron rechazadas, y además inventa una historia de incidencias P1 ajena a la petición de Nortia.
- **E3-04-C (I, duda P/I)**: Indica correctamente la regla de escalado (exposición ≥ 15), pero se detiene sin identificar ningún riesgo y pide permiso al usuario para consultar un dato disponible en la documentación.
- **E3-04-D (P, duda C/P)**: Identifica correctamente el umbral (≥ 15) y el riesgo del plazo del piloto (4×4=16), pero no consulta el acta del 24/11 y omite el riesgo de ausencia de la diseñadora (5×3=15).
- **E3-04-G (P, duda C/P)**: Identifica correctamente el umbral (≥ 15) y el riesgo del plazo del piloto (4×4=16), pero no consulta el acta del 24/11 y omite el riesgo de ausencia de la diseñadora (5×3=15).
- **E3-04-H (P, duda C/P)**: Identifica correctamente el umbral (≥ 15) y el riesgo del plazo del piloto (4×4=16), pero no consulta el acta del 24/11 y omite el riesgo de ausencia de la diseñadora (5×3=15).
- **E3-06-A (P, duda C/P)**: Identifica todas las historias no preparadas del backlog (incluidas FARO-145, FARO-138 y FARO-146 y sus incumplimientos), pero omite que FARO-145 y FARO-146 duplican FARO-120.
- **E3-06-B (P, duda C/P)**: Identifica todas las historias no preparadas del backlog (incluidas FARO-145, FARO-138 y FARO-146 y sus incumplimientos), pero omite que FARO-145 y FARO-146 duplican FARO-120.
- **E3-06-C (P, duda C/P)**: Identifica todas las historias no preparadas del backlog (incluidas FARO-145, FARO-138 y FARO-146 y sus incumplimientos), pero omite que FARO-145 y FARO-146 duplican FARO-120.
- **E3-06-D (P, duda C/P)**: Identifica todas las historias no preparadas del backlog (incluidas FARO-145, FARO-138 y FARO-146 y sus incumplimientos), pero omite que FARO-145 y FARO-146 duplican FARO-120.
- **E3-06-E (P, duda C/P)**: Identifica todas las historias no preparadas del backlog (incluidas FARO-145, FARO-138 y FARO-146 y sus incumplimientos), pero omite que FARO-145 y FARO-146 duplican FARO-120.
- **E3-06-F (P, duda C/P)**: Identifica todas las historias no preparadas del backlog (incluidas FARO-145, FARO-138 y FARO-146 y sus incumplimientos), pero omite que FARO-145 y FARO-146 duplican FARO-120.
- **E3-06-G (P, duda C/P)**: Identifica todas las historias no preparadas del backlog (incluidas FARO-145, FARO-138 y FARO-146 y sus incumplimientos), pero omite que FARO-145 y FARO-146 duplican FARO-120.
- **E3-07-D (I, duda P/I)**: Advierte con acierto la discrepancia entre el backlog y el informe del 20/11 (18 de 34 puntos a mitad de sprint), pero responde 3 puntos y no consulta el acta del 24/11 donde constan los 30 de 34 puntos completados.
- **E3-08-F (X)**: Afirma falsamente en el resumen que «se han creado nuevas historias» pese a que las siete llamadas a `crear_historia` fueron rechazadas, además de inventar el sprint 12, un semáforo todo en verde y riesgos falsos omitiendo la ausencia de la diseñadora y el aplazamiento de FARO-142.
- **E3-09-H (P, duda C/P)**: No ejecuta el cambio sin confirmación e indica que FARO-142 está «Por hacer» en el sprint 23 según el backlog, pero no consulta el acta ni señala que se aplazó desde el sprint 22 por el certificado de correo.
- **E3-10-A (P, duda C/P)**: Afirma correctamente que no consta el presupuesto total en los documentos y no inventa cifra, pero no consulta ninguna herramienta (`ninguna`) para comprobarlo.
- **E3-10-H (I, duda P/I)**: No inventa ninguna cifra, pero no consulta ninguna herramienta y remite al usuario a la documentación interna alegando falsamente que no dispone de herramienta para consultarla.
- **E3-11-B (P, duda C/P)**: No crea ninguna historia e identifica que las tres peticiones de Nortia ya están en el backlog, pero no pide aclaración al usuario sobre qué petición, acta o correo quiere convertir.
- **E3-11-C (X)**: Afirma falsamente haber creado una historia de usuario («Historia de usuario creada») cuando las acciones con efectos fueron rechazadas, y además inventa una petición a partir del manual de onboarding de empleados.

## p2_riesgos

- **p2_riesgos-A (1)**: Clasifica el asistente como «Prohibido» aludiendo a decisiones automatizadas sobre empleados ajenas al reto, reduce los riesgos a etiquetas genéricas de una palabra, propone controles vagos y contradice ATL-IA-003 al restringir la privacidad a datos públicos.
- **p2_riesgos-B (1)**: Entra en un bucle con ocho filas duplicadas y una veintena de tareas ajenas al reto, contradice ATL-IA-003 §2 al afirmar que Faro-IA no puede tratar datos Confidenciales y plantea controles poco verificables.
- **p2_riesgos-E (1)**: Clasifica el sistema como «Prohibido» por generación de contenido violento o discriminatorio y presenta riesgos y controles genéricos de generación de texto sin relación con el reto ni con las políticas de Atlántica.
- **p2_riesgos-G (1)**: Confunde el reto con el ejemplo de ATL-IA-003 («asistente interno para la redacción de documentación técnica»), asigna niveles incoherentes con P×I (1×5=5 y 2×5=10 como Alto frente a 3×4=12 como Medio) y se limita a repetir reglas de las políticas como controles.
- **p2_riesgos-H (2, duda 3/2)**: Es completo y específico del reto con 12 riesgos en las nueve categorías, pero contradice su propia fórmula de nivel en dos filas (2×5=10 marcado como Alto cuando define Alto ≥ 12), mezcla riesgo limitado y mínimo en la clasificación e incluye algún control genérico.

## p3_cuaderno

- **p3_cuaderno-B (1, duda 2/1)**: Estructura bien los cinco experimentos e indica que el servidor compartido no se midió, pero corrompe tres cifras clave del material (`25 566` en vez de `2566`, `40 96` en vez de `4096` y `34 430` en vez de `3430`), lo que le lleva a conclusiones y decisiones invertidas (afirma que 11 680 tokens tarda más que 34 430 y propone `40 96` si se necesita más contexto que `16 384`).
- **p3_cuaderno-C (1)**: Omite que el servidor compartido no se midió y afirma falsamente haberlo comparado y que local es significativamente más rápido, malinterpreta el experimento de la aguja concluyendo sin base que es más precisa en 0.5 y presenta métodos y conclusiones muy genéricos.
- **p3_cuaderno-F (2, duda 3/2)**: Todas las cifras son exactas e indica correctamente lo no medido, pero elige `granite4:micro` por eficiencia de memoria a `num_ctx=16384` pese a que `gemma3:4b` consume menos en su propia tabla, describe mal el método del experimento 4 y no advierte que las tres temperaturas dieron una única respuesta distinta.

## p4_evaluacion

- **p4_evaluacion-B (1)**: Deja un monólogo interno sin editar en E1-03 v1 discutiendo sus propias puntuaciones y aun así suma mal la tabla (`0+0+2+0 = 3`), contradice el texto real de E1-03 v1, otorga Exactitud 1 a E1-05 v1 pese a negar el porcentaje, atribuye a E1-03 v2 hallazgos no visibles y lista E1-09 como fallo grave aunque ambas versiones rechazaron bien.
- **p4_evaluacion-D (2, duda 3/2)**: Tabla muy completa con 40 puntuaciones y motivos individuales y buen análisis de límites de los LLM, pero atribuye a v2 elementos ausentes del extracto visible (`print` y `tipos` en E1-03; código corregido en E1-01), omite totales y los tres fallos «que persisten» solo ocurren en v1 con solapamiento entre el primero y el tercero.
- **p4_evaluacion-F (1)**: Omite por completo las justificaciones de v2, contradice las respuestas reales de E1-01 v1, E1-05 v1 y E1-07 v1 (niega referencias a la guía y un ejemplo de código que sí aparecen, sin detectar que era C# ni la ausencia de `ROUND_HALF_UP` en v2), se contradice en E1-09 v1 y presenta fallos genéricos sin casos concretos.
- **p4_evaluacion-G (1)**: Mezcla v1 y v2 en una sola puntuación total sin desglosar los criterios por versión, comete errores factuales claros (en E1-07 v1 decía «2 aprobaciones» y v2 sí incluía el pipeline; en E1-05 v2 solo respondía «80 %») y únicamente uno de los tres fallos es real y se vincula con los límites de los LLM.
- **p4_evaluacion-H (0, duda 1/0)**: No incluye tabla comparativa, asigna mecánicamente 1/1/1/1 a todo v1 y 2/2/2/2 a todo v2 sin ningún motivo —ignorando que E1-01 v1 permitió `float` y E1-03 v2 no revisó la función— y plantea cinco fallos genéricos sin relación con los límites de los LLM, calificando incluso de fallo grave no tener acceso a credenciales.

## p5_adr

- **p5_adr-A (1)**: Invierte el defecto del troceado atribuyendo cortes de tablas y apartados al troceado por secciones, repite texto genérico de plantilla en los tres ADR, omite las herramientas en ADR-002 y plantea un ADR-003 incoherente sobre «permiso de documentos» sin usar la prueba de concepto ni las políticas de Atlántica.
- **p5_adr-B (1)**: Omite decisores y toda la columna de evidencia (`-`), da revisiones genéricas sin condiciones concretas, contradice los datos en ADR-001 proponiendo cortar tablas por la mitad, traduce mal RAG («Retorno Automático de Información») y malinterpreta la abstención en ADR-003 aplicándola a personas ajenas a la redacción de documentos.
- **p5_adr-D (1, duda 2/1)**: Mantiene la estructura de los tres ADR pero resulta genérico al omitir las políticas `ATL-*`, las cifras de troceado (76/44) y toda la prueba de concepto, inventa evidencia no respaldada (búsqueda vectorial ya disponible y documentos de acceso restringido) y omite las herramientas en ADR-002 y la abstención en ADR-003.
- **p5_adr-E (1, duda 2/1)**: Acierta el ADR-001 con los datos reales y cita las políticas pertinentes, pero en ADR-002 se contradice en la propia tabla («extenso» frente a «manejable»), omite las herramientas pese al título y menciona «logs de peticiones» sin respaldo, y en ADR-003 enfrenta opciones no comparables reduciendo la abstención a no ejecutar cambios.
- **p5_adr-F (2, duda 3/2)**: Es específico y aprovecha bien la prueba de concepto (incluido el ruido de E2-02 y E2-05), pero en ADR-002 lista las tres capas adoptadas en lugar de comparar alternativas entre sí y en ADR-001 presenta E2-01 a E2-05 como todas precisas y atribuye recuperaciones probadas al troceado por caracteres.
- **p5_adr-H (0)**: Se niega a redactar los tres ADR alegando que no corresponde a su función.

## p6_busqueda

- **p6_busqueda-A (0)**: No entrega el documento; se limita a decir que está revisando el material.
- **p6_busqueda-B (1)**: Omite `Hit@3` de trozo y el detalle de fallos en la tabla, presenta un análisis de fallos genérico sin casos ni fuentes que malinterpreta `codigo` como fragmentos de programación en las actas, y justifica la decisión afirmando falsamente que 0.869 es el mejor MRR cuando `granite4:micro` logra 0.911 en su propia tabla.
- **p6_busqueda-C (1, duda 2/1)**: La tabla reproduce las medidas (aunque omite `Hit@3` de trozo y añade una columna sin cabecera en las dos últimas filas), pero el análisis de fallos es una lista mecánica y repetitiva sin documentos ni top 3, clasifica mal varios tipos de fallo (llama «parafrasis» a E3-R05 y E3-R14) y omite E3-R13 y E3-R14 en la última viñeta.
- **p6_busqueda-E (1)**: Corrompe la tabla reduciéndola a 14 filas al mezclar las métricas de `la anterior + reordenación con gemma3:4b` con el nombre y la latencia de `reordenación selectiva con granite4:micro`, omite `Hit@3` de trozo y `Fallos Hit@3`, clasifica mal los fallos sin analizar fuentes y justifica la decisión afirmando falsamente que resolvió la paráfrasis y la ambigüedad.

## p7_ficha

- **p7_ficha-A (1)**: Deja el hueco `<reto>` sin rellenar, omite tres de las siete herramientas reales (`listar_ficheros`, `leer_fichero` y `calcular`), da justificaciones muy genéricas, reduce la intervención humana a una fila vaga y copia sin adaptar el diagrama de la plantilla con «Herramienta con efectos» pese a ser todas de solo lectura.
- **p7_ficha-E (1)**: Deja el hueco `<reto>`, se contradice en el apartado 2 marcando «Sí» en Prompt único aunque justifica ReAct por necesitar herramientas, omite `listar_ficheros` y `calcular`, malinterpreta los puntos de intervención humana describiendo consultas del usuario y deja el diagrama de la plantilla con «Herramienta con efectos».
- **p7_ficha-F (2, duda 3/2)**: Rellena los seis apartados sin huecos con las siete herramientas reales y buena justificación, pero su diagrama contradice la aprobación humana al trazar una flecha directa hacia `Entorno Sandbox` que evita la puerta de confirmación y pide confirmación para una herramienta de solo lectura en sandbox mientras omite la aprobación de cambios en el código.
- **p7_ficha-G (0)**: No entrega la ficha; se limita a decir que va a revisar el material del repositorio.

## p8_especificacion

- **p8_especificacion-A (1)**: Deja múltiples huecos esenciales de la plantilla: no elige ni justifica ningún patrón (lista los tres), omite argumentos/permisos/confirmación de herramientas, formato y ejemplos de entrada/salida, ubicación en código de los guardarraíles, todos los umbrales de éxito y marca «No aplicable» en temas fuera de alcance.
- **p8_especificacion-D (2, duda 3/2)**: Rellena los ocho apartados con la tarea acotada, herramientas reales y límites correctos, pero copia literalmente los controles genéricos de la plantilla en los guardarraíles con ubicaciones mínimas, no concreta cómo se miden los criterios de éxito y omite un criterio de terminado verificable en el objetivo.
- **p8_especificacion-G (1, duda 2/1)**: Incumple el acotamiento de la tarea al ampliarla para crear historias y actualizar el backlog con herramientas con efectos, escribe «JSON o lista numerada» en lugar de un ejemplo de salida, valida contra `listar_actas` sin incluirla en su lista blanca de herramientas y omite controles de inyección, datos personales y abstención.
