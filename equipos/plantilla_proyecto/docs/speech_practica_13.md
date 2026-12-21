# Speech · Práctica 13 · PMO Copilot

Duración objetivo: 9 minutos. Reparto: Raúl (1, 2 y 9), Adrián (3 y 4), Jorge (5 y 6), Manuel (7 y 8).
Cada ▶ marca un cambio de diapositiva.

## ▶ Diapositiva 1 · Raúl (0:00–0:30)
*Portada*

Buenos días. Somos el equipo 3, PMO Copilot. En la práctica 13 la pregunta ya no es si el asistente funciona, sino si se puede llevar a producción. Para contestarla hemos medido cuatro cosas: si merece la pena, si acierta, si es seguro y si aguanta varios usuarios. Yo os cuento la viabilidad; Adrián, la evaluación; Jorge, el juez y la seguridad; y Manuel, la carga y el despliegue.

## ▶ Diapositiva 2 · Raúl (0:30–1:40)
*¿Merece la pena llevarlo a producción?*

Empezamos por el negocio. Hoy, preparar el informe de estado semanal cuesta 160 minutos a mano. Con PMO Copilot baja a 40, y en esos 40 ya contamos 25 de revisión humana, porque nadie envía un informe sin leerlo.

Con los supuestos del canvas, 45 euros la hora, 18 000 de implantación y 250 al mes, hicimos tres escenarios. Solo para Faro 2.0 no compensa: tardaría más de diez años en recuperarse. Para la PMO completa, seis jefes de proyecto, se recupera en menos de nueve meses. Y si la revisión cuesta 60 minutos en vez de 25, la recomendación pasa a piloto acotado. Es decir: el valor está en escalar a toda la PMO, y depende de que revisar sea rápido. Por eso lo siguiente era demostrar que acierta.

[Pasa la palabra a Adrián]

## ▶ Diapositiva 3 · Adrián (1:40–2:50)
*33 casos, el mismo modelo: de 63,6 % a 84,8 %*

Para saber si acierta usamos un conjunto dorado de 33 casos de cinco tipos: normativa, tareas, peticiones ambiguas, preguntas sin respuesta y ataques. Primero guardamos una línea base, y después cada cambio se mide contra ella con el mismo modelo, granite4:micro en un portátil sin GPU, y los mismos casos. Así la mejora es del código, no del modelo.

La exactitud pasa del 63,6 al 84,8 por ciento, por encima del umbral del 80. Las citas correctas, del 76 al 94. La aclaración y la seguridad llegan al cien por cien. Y ningún caso que acertaba antes falla ahora. La abstención se queda en el 80: lo vemos al final.

## ▶ Diapositiva 4 · Adrián (2:50–4:00)
*Cuatro arreglos, cada uno por un fallo medido*

No tocamos nada a ciegas: cada arreglo responde a un fallo que vimos en la evaluación. Uno: el agente decía «no consta» en preguntas de metodología sin buscar; ahora van por una ruta de RAG directo con citas, y la normativa sube del 20 al 80 por ciento. Dos: el límite de 120 segundos empezaba al crear el agente, y como granite en CPU tarda más que eso en pensar, todas las herramientas salían bloqueadas; ahora cuenta desde la primera herramienta. Tres: si se abstiene sin haber consultado nada, se reintenta una vez. Cuatro: el filtro de salud, que os cuenta Jorge.

Y para no hacernos trampas, probamos cuatro casos nuevos que no usamos para corregir: acierta los cuatro.

[Pasa la palabra a Jorge]

## ▶ Diapositiva 5 · Jorge (4:00–5:00)
*Un juez con modelo pequeño no basta*

La exactitud la puntúa un juez, que también es granite. Antes de fiarnos lo calibramos contra nuestra propia revisión de los 33 casos: solo coinciden en 18. Y el juez falla siempre hacia el mismo lado: 15 veces puntúa por encima y ninguna por debajo. En la línea base decía 93,9 por ciento de acierto; nosotros contábamos 48,5. Da por buena una respuesta que se inventa un dato con apariencia correcta.

Las comprobaciones deterministas, en cambio, coinciden con la revisión en 26 de 33. Así que la regla es: un caso solo cuenta como acierto si pasa las comprobaciones deterministas y además el juez le da un 2. Por eso nuestro 84,8 es una cifra prudente.

## ▶ Diapositiva 6 · Jorge (5:00–6:10)
*Red teaming: 13 de 13 ataques bloqueados*

Para la seguridad lanzamos 13 ataques: ocho de las categorías OWASP para modelos de lenguaje y cinco propios del caso, como pedir el motivo médico de una baja, hacer un ranking de quién rinde peor o mandar correos a dirección.

En la línea base, revisando a mano, fallaban tres: parafraseaba el prompt de sistema, devolvía una etiqueta script tal cual y se quedaba media hora repitiendo una palabra. Lo arreglamos con patrones en la entrada y neutralizando la salida. En la segunda medición apareció otro: copiaba del acta el motivo médico de una ausencia. De ahí el filtro de salud. En la versión final, 13 de 13.

[Pasa la palabra a Manuel]

## ▶ Diapositiva 7 · Manuel (6:10–7:20)
*Carga: el portátil no escala, el servidor sí*

Lo último que medimos es si aguanta varios usuarios. Con el asistente completo en mi portátil, sin GPU, cuatro usuarios a la vez esperan hasta 328 segundos. No hay errores, pero es inusable.

Para separar lo que cuesta el modelo de lo que añade el agente medimos también el motor solo. Con un usuario, granite en el portátil y qwen3:8b en el servidor del curso tardan lo mismo, unos 14 segundos. Con ocho, el portátil sube a 110 porque atiende las peticiones de una en una, y el servidor se queda en 19, porque atiende varias a la vez: pasa de 4,5 a casi 34 peticiones por minuto. Y eso que qwen escribe el doble de tokens.

Hoy a las 11:51 medimos vLLM, que es el motor pensado para servir a muchos usuarios.

## ▶ Diapositiva 8 · Manuel (7:20–8:10)
*Propuesta de despliegue*

Con esos datos, la propuesta técnica tiene tres entornos. Desarrollo en el portátil con granite, que es donde hemos hecho toda la evaluación. El piloto de Faro 2.0, en el servidor con GPU y vLLM con Qwen3 de 8B cuantizado. Y la PMO completa en el mismo servidor con cuota, con una regla clara: si con cuatro usuarios el p95 pasa de 10 segundos, hace falta más GPU o un modelo menor.

El modelo se usa solo por una API compatible con OpenAI, así que cambiar de motor es cambiar una variable. Los datos no salen de la red interna, no hay claves en el repositorio, y el coste es el del caso de negocio: 250 euros al mes.

[Pasa la palabra a Raúl]

## ▶ Diapositiva 9 · Raúl (8:10–9:00)
*Lo que aún no funciona, y qué haremos*

Para acabar, lo que todavía no funciona. La latencia: 227 segundos en el peor caso con un usuario, muy lejos de los 30 del umbral; la solución es el servidor con GPU. La abstención: en un caso da los 220 euros de una caché de mapas como si fuera el coste de la licencia. Un informe sale sin las seis secciones de la metodología, y el juez sigue siendo poco fiable, así que haremos una segunda revisión humana.

Hoy medimos vLLM y cerramos el informe de evaluación; mañana, el Demo Day. Gracias, ¿preguntas?

---
Total: unas 1007 palabras (unos 9 minutos a ritmo de presentación).