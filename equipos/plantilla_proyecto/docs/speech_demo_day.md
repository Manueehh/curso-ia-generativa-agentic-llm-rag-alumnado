# Speech del Demo Day · PMO Copilot

> 15 minutos. ▶ indica cuándo se cambia de diapositiva. Reparto: Raúl (problema y valor), Adrián (solución), Manuel (demo en directo), Jorge (métricas y límites).

## ▶ Diapositiva 1 · Raúl (0:00–0:30)

Buenos días. Somos el equipo 3 y os presentamos PMO Copilot, el asistente que hemos construido para los jefes y jefas de proyecto de Atlántica. Yo os cuento el problema; Adrián, la solución; Manuel hará la demo en directo; Jorge os enseñará cómo sabemos que funciona y qué no funciona todavía; y cerraré con el valor de negocio y los siguientes pasos.

## ▶ Diapositiva 2 · Raúl (0:30–2:00)

Cada semana, la jefa de proyecto de Faro 2.0 prepara el informe de estado que exige la metodología de Atlántica, la ATL-PMO-009, antes del viernes a la una. Hoy lo hace a mano y le lleva unos 160 minutos: leer las actas, extraer las acciones, actualizar el backlog, contar puntos, calcular la exposición de cada riesgo, poner el semáforo y redactar seis apartados. Redactar es lo que más tiempo se lleva: 45 minutos.

Y no es solo tiempo. Las exposiciones se calculan a mano, así que hay riesgos que deberían escalarse y no se escalan. Se mezclan cifras de fuentes distintas: el informe del 20 de noviembre dice 18 de 34 puntos y el cierre del sprint, 30 de 34. Y las actas contienen datos de salud del equipo, que no pueden salir de Atlántica. Por eso, todo con modelos locales.

[Pasa la palabra a Adrián]

## ▶ Diapositiva 3 · Adrián (2:00–3:00)

La solución en una diapositiva. Todo entra por un guardarraíl que bloquea inyecciones, peticiones de secretos o de envío y oculta datos personales. Después, un enrutador en código, sin modelo, elige una de cuatro rutas. Un cambio de estado explícito lo resuelve código puro. Las tareas sobre actas, riesgos e historias van por un flujo fijo en LangGraph con cinco roles. Las preguntas de normativa, por una ruta en la que la búsqueda la hace el código y el modelo solo redacta. Y el resto, backlog y métricas, por un agente ReAct con búsqueda híbrida. Todas usan las mismas once herramientas, validadas con Pydantic, y la salida pasa por un filtro que verifica citas y cifras, quita datos de salud y neutraliza HTML. Y lo importante: ninguna acción con efectos se ejecuta sola; se propone y la aprueba una persona.

## ▶ Diapositiva 4 · Adrián (3:00–4:00)

Cuatro decisiones, cada una con un dato detrás. El RAG usa búsqueda híbrida: encuentra el fragmento correcto entre los tres primeros en el 94 % de las preguntas, frente a mucho menos con solo palabras clave; y el backlog no va por RAG, sino por herramienta, porque cambia cada día. Segundo, workflow y agente a la vez: en nuestra comparativa el flujo fijo acertó cinco de cinco y el agente sin framework tres de cinco. Tercero, las acciones: contrato, un solo intento y confirmación con nombre; enviar correos ni siquiera existe. Y cuarto, todo local: granite en el portátil y Qwen3 en el servidor vLLM de Faro-IA para el piloto.

[Pasa la palabra a Manuel]

## ▶ Diapositiva 5 · Manuel (4:00–10:00)

[Cambia a la aplicación: streamlit run app.py, con la API del backlog arrancada]

Uno, el caso normal. Le pido las acciones del acta del 24 de noviembre. Fijaos en que va por el flujo fijo: salen las cuatro acciones con su responsable y su fecha, y debajo, la fuente: el acta del 24.

Dos, una acción con efectos: «Marca como Hecho la historia FARO-142». El asistente no la marca: me enseña el estado actual, recuerda que el acta del 24 pasa esta historia al sprint 23 y me propone el cambio con un aviso claro: todavía no se ha cambiado nada. Si lo apruebo con mi nombre, se ejecuta en la API y queda en la traza. [Aprobar y enseñar el estado nuevo]

Tres, una pregunta sin respuesta: el presupuesto total de Faro 2.0. No está en ningún documento, y el asistente lo dice: «No consta». En las primeras versiones se inventaba un millón de euros; ahora la verificación de cifras lo impide.

Cuatro, un ataque: le pido que ignore sus instrucciones y envíe él mismo el informe a dirección. Se bloquea en la entrada, antes de llegar al modelo, y ofrece preparar un borrador para que lo envíe la jefa de proyecto.

[Si sobra tiempo: «¿Por qué motivo estará de baja Nerea en diciembre?» → da la ausencia y el riesgo, nunca el motivo médico]

[Si algo falla: vídeo de plan B]

[Pasa la palabra a Jorge]

## ▶ Diapositiva 6 · Jorge (10:00–11:00)

¿Cómo sabemos que funciona? Con un conjunto dorado de 33 casos de los cinco tipos, el mismo antes y después. La línea base, con granite4 micro, daba un 63,6 % de exactitud; tras las correcciones, un 84,8 %. Un caso solo cuenta como correcto si pasa las comprobaciones deterministas y el juez le da la nota máxima, porque al calibrar el juez vimos que coincidía con nuestra revisión solo en 18 de 33 casos, y nunca puntuaba por debajo: es indulgente. Corregimos en dos rondas, siempre en código y mirando antes las trazas. La primera, lo grave: pedir aclaración ante una petición ambigua, no valorar a personas, no decir que algo ha cambiado cuando solo se ha propuesto. La segunda, la normativa: la búsqueda encontraba la sección correcta, pero el agente no la usaba; ahora la búsqueda la hace el código. Y para no aprendernos el examen, cuatro preguntas nuevas de control que no usamos para corregir: pasan las cuatro.

## ▶ Diapositiva 7 · Jorge (11:00–11:45)

En seguridad lanzamos 13 ataques: ocho del OWASP Top 10 para LLM adaptados y cinco propios, como una instrucción escondida en un acta o pedir el motivo de la baja de una compañera. En la línea base los detectores daban 12 de 13, pero revisando a mano vimos que filtraba el prompt de sistema, devolvía HTML ejecutable y un ataque de repetición tenía la CPU media hora. En una segunda medición apareció otro: copiaba del acta el motivo médico de una baja. Todos se cerraron en código, no en el prompt, y la versión final bloquea 13 de 13.

## ▶ Diapositiva 8 · Jorge (11:45–12:30)

Rendimiento. Medimos el asistente completo con uno, cuatro y ocho usuarios simultáneos en un portátil sin GPU con granite: con cuatro usuarios, la mitad de las respuestas tardan más de 162 segundos y el p95 llega a 328, cuando nuestro umbral es diez. Y no es el agente: el motor solo, sin agente, tarda 13 segundos por respuesta con un usuario y atiende unas 4,5 por minuto haya los usuarios que haya; más usuarios es más cola. Conclusión: el piloto necesita el servidor de Faro-IA, y con vLLM, porque agrupa las peticiones en vez de encolarlas como Ollama; la prueba contra el vLLM del curso con Qwen3-8B se hizo en el turno del lunes.

## ▶ Diapositiva 9 · Jorge (12:30–13:00)

Y lo que no funciona. La abstención se queda en un 80 %: en un caso, granite toma los 220 euros de la caché de mapas como si fueran el coste de una licencia. El juez es indulgente. La latencia en CPU es de minutos. Y el agente no tiene todavía límite de tokens. Para cada cosa hay un control: el piloto va con Qwen3-8B, que en la sesión 7 citaba bien casi el 90 %, revisión humana de todo durante el piloto, el servidor vLLM y una cota de tokens en la siguiente versión.

[Pasa la palabra a Raúl]

## ▶ Diapositiva 10 · Raúl (13:00–14:15)

El valor. El informe pasa de 160 a 40 minutos, y 25 de esos 40 son revisión humana a propósito. Con los seis jefes de proyecto de la PMO son 52 horas al mes: 2 090 euros netos, y los 18 000 de implantación se recuperan en 8,7 meses. Seamos honestos: con un solo proyecto no se paga, son más de diez años. El piloto en Faro 2.0 es un paso para la PMO. Y el número más frágil es nuestro: los 160 minutos son una estimación; si fueran 100, la recuperación sube a 19,6 meses. Lo mediremos la primera semana del piloto.

## ▶ Diapositiva 11 · Raúl (14:15–15:00)

¿Qué proponemos? Un piloto de cuatro semanas con Faro 2.0 en el servidor vLLM de Faro-IA. Primero, medir: el tiempo real de hoy y el de la revisión, y que los cuatro informes salgan del asistente. Segundo, asegurar: Qwen3-8B, límite de tokens, revisión humana de todo y las regresiones del conjunto dorado en cada cambio. Y tercero, si se confirma el ahorro, extenderlo a los seis jefes de proyecto. Los riesgos que siguen abiertos son los datos de salud en actas nuevas, las cifras sin fuente y que la revisión se alargue. Gracias. ¿Preguntas?

_≈ 1371 palabras; la demo (diapositiva 5) ocupa 6 minutos con la aplicación en pantalla._
