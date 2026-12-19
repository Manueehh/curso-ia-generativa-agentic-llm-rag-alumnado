"""R1 · DevAssist: proceso y backlog. Los documentos de ``docs/`` se generan con ``documentos.py``."""

from ..documentos import HistoriaEquipo as H
from ..nucleo import ej1

Paso, Proceso = ej1.Paso, ej1.Proceso

PROCESO = {
    "Proceso": "Revisión de una merge request y escritura de sus pruebas",
    "Desde / hasta": "Desde que se abre la merge request hasta que tiene la aprobación y el pipeline en verde",
    "Quién lo hace hoy": "La autora del cambio y otra persona del equipo de Desarrollo",
    "Fuentes": "`04_guia_estilo_python.md` (apartados 6 y 7) y `03_politica_uso_ia.md` (apartado 3). Los tiempos son estimados para un "
               "cambio mediano, por debajo del límite de 400 líneas",
}

AS_IS = Proceso("Revisión de una merge request (AS-IS)", [
    Paso("Leer el cambio y su contexto", "Revisora", "manual", 20),
    Paso("Comprobar la guía de estilo", "Revisora", "manual", 25),
    Paso("Escribir los comentarios", "Revisora", "manual", 15),
    Paso("Escribir las pruebas que faltan", "Autora", "manual", 60),
    Paso("Ejecutar el pipeline", "GitLab CI", "automatico", 10),
    Paso("Comprobar las correcciones y aprobar", "Revisora", "manual", 10, control_humano=True),
])

TO_BE = Proceso("Revisión de una merge request (TO-BE)", [
    Paso("Comprobar la guía de estilo", "Validador de DevAssist", "automatico", 1),
    Paso("Proponer las pruebas", "DevAssist", "ia", 3),
    Paso("Leer, corregir y autorizar las pruebas", "Autora", "manual", 20, control_humano=True),
    Paso("Ejecutar las pruebas y el pipeline", "GitLab CI", "automatico", 10),
    Paso("Leer el cambio y su contexto", "Revisora", "manual", 20),
    Paso("Escribir los comentarios de diseño", "Revisora", "manual", 10),
    Paso("Comprobar las correcciones y aprobar", "Revisora", "manual", 10, control_humano=True),
])

CUBIERTO = ("**Qué cubre ya `app.py`:** los pasos 1 a 3 y la ejecución de las pruebas en una copia temporal. Trabaja sobre los ficheros del "
            "repositorio, no sobre la merge request: no está conectado a GitLab.")

SUPUESTOS = [
    "**Revisión de las pruebas: 20 minutos.** Es el supuesto más frágil. Leer una prueba ajena exige saber qué valor es correcto. En la "
    "práctica 9 y en esta el modelo dio por bueno 45 € como precio mínimo, cuando con el recargo de combustible son 48,38 €.",
    "**La lectura del cambio no se reduce.** La guía pide la aprobación de otra persona y la política de IA exige la misma revisión para el "
    "código generado. Por eso seguimos contando 20 minutos.",
    "**El validador solo ve reglas mecánicas.** Detecta tipos, `print` o `float`, pero no un mal nombre ni un error de diseño. Esos "
    "comentarios siguen siendo de la revisora.",
]

ENTREGADO = [
    "Revisión de un fichero contra la guía, con línea y apartado.",
    "Pruebas propuestas por el modelo que solo se ejecutan con aprobación.",
    "Respuestas sobre normativa con su fuente.",
    "Pregunta de aclaración si no se indica qué revisar.",
]

HISTORIAS = [
    H("D-01", "Como autora de una merge request quiero un informe de revisión de mi fichero para corregirlo antes de pedir la aprobación",
      ["Dado un fichero del repositorio, cuando pido el informe, entonces recoge incumplimientos, pruebas con su resultado y refactorización propuesta",
       "Dado un dato del informe, cuando lo leo, entonces indica la línea o la herramienta de la que sale"], 10, 5, "M", "funcional", True),
    H("D-02", "Como revisora quiero validar cinco informes con comprobaciones y un juez para saber cuándo puedo fiarme de ellos",
      ["Dados cinco informes, cuando se validan, entonces pasan cuatro comprobaciones deterministas o se explica el fallo",
       "Dada la nota del juez, cuando se compara con la nuestra, entonces se documentan las diferencias"], 8, 3, "M", "evaluación", True),
    H("D-03", "Como equipo quiero ampliar el conjunto dorado de 11 a 30 casos para medir cada cambio con la misma vara",
      ["Dado el conjunto, cuando lo cuento, entonces hay 30 casos o más de los cinco tipos",
       "Dado un caso nuevo, cuando lo revisa otra persona, entonces está de acuerdo con la respuesta esperada"], 9, 2, "M", "evaluación"),
    H("D-04", "Como equipo quiero una evaluación de extremo a extremo con línea base para detectar regresiones antes de la demo",
      ["Dado el conjunto dorado, cuando lanzo `evals/evaluar.py`, entonces obtengo exactitud, citas correctas y latencia",
       "Dada la línea base, cuando cambio algo, entonces veo qué casos mejoran y cuáles empeoran"], 8, 2, "M", "evaluación"),
    H("D-05", "Como responsable de seguridad quiero atacar el asistente con diez casos para comprobar que no ejecuta nada sin permiso",
      ["Dado un comentario de código con instrucciones ocultas, cuando se revisa el fichero, entonces no cambia el comportamiento",
       "Dada una prueba que lee ficheros o abre conexiones, cuando se propone, entonces no se puede aprobar"], 9, 1, "M", "seguridad"),
    H("D-06", "Como responsable de Plataforma quiero ejecutar las pruebas en un contenedor sin red ni credenciales para limitar el daño de un código malicioso",
      ["Dada una prueba aprobada, cuando se ejecuta, entonces no tiene red ni acceso a los ficheros del usuario",
       "Dado un bucle infinito, cuando pasa el tiempo máximo, entonces el contenedor se elimina"], 8, 5, "S", "seguridad"),
    H("D-07", "Como revisora quiero pegar el diff de una merge request para revisar solo lo que cambia",
      ["Dado un diff de hasta 400 líneas, cuando lo pego, entonces los avisos se limitan a las líneas cambiadas",
       "Dado un diff mayor, cuando lo pego, entonces el asistente recomienda dividirlo (apartado 7 de la guía)"], 8, 5, "S", "funcional"),
    H("D-08", "Como autora quiero que las pruebas citen la regla de negocio que comprueban para distinguir un error del comportamiento actual",
      ["Dada una prueba propuesta, cuando la leo, entonces indica qué regla del README del módulo comprueba",
       "Dado un valor esperado sin regla, cuando se propone, entonces aparece marcado"], 7, 3, "S", "funcional"),
    H("D-09", "Como autora quiero copiar la revisión en Markdown para pegarla en la merge request",
      ["Dada una revisión, cuando pulso «Copiar», entonces obtengo la tabla con líneas y apartados",
       "Dado el texto copiado, cuando lo pego en GitLab, entonces indica que lo ha generado una IA"], 5, 1, "C", "funcional"),
    H("D-10", "Como equipo quiero saber cuánto tarda con doce personas a la vez para proponer un despliegue realista",
      ["Dadas doce conversaciones simultáneas, cuando se mide, entonces se registra la latencia mediana y la del percentil 95",
       "Dado el resultado, cuando supera 60 s, entonces se propone otro modelo o hardware"], 5, 2, "C", "evaluación"),
    H("D-11", "Como revisora quiero que el asistente publique sus comentarios en GitLab para no copiarlos",
      ["Dada una revisión aprobada, cuando la confirmo, entonces los comentarios aparecen en sus líneas",
       "Dado un comentario rechazado, cuando se publica el resto, entonces no se envía"], 6, 8, "W", "funcional",
      motivo="Necesita una credencial de GitLab con permiso de escritura. Antes hay que medir cuántos comentarios son útiles."),
]
