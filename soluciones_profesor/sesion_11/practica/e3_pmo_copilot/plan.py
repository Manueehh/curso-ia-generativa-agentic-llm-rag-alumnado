"""R3 · PMO Copilot: proceso y backlog. Los documentos de ``docs/`` se generan con ``documentos.py``."""

from ..documentos import HistoriaEquipo as H
from ..nucleo import ej1

Paso, Proceso = ej1.Paso, ej1.Proceso

PROCESO = {
    "Proceso": "Informe de estado semanal de Faro 2.0",
    "Desde / hasta": "Desde las actas de la semana hasta el informe enviado a dirección",
    "Quién lo hace hoy": "La jefa de proyecto, cada viernes antes de las 13:00",
    "Fuentes": "`09_metodologia_proyectos.md` (apartados 4 a 6), actas de noviembre e `informe_estado_2026-11-20.md`. El AS-IS es el del "
               "ejercicio 1 (145 minutos); los tiempos del TO-BE son estimaciones del equipo",
}

AS_IS = Proceso("Informe de estado semanal (AS-IS)", list(ej1.AS_IS.pasos))

TO_BE = Proceso("Informe de estado semanal (TO-BE)", [
    Paso("Extraer acciones y riesgos de las actas", "PMO Copilot", "ia", 2),
    Paso("Calcular avance, exposición y semáforo", "Reglas de la metodología", "automatico", 1),
    Paso("Comparar actas y backlog y aprobar los cambios", "Jefa de proyecto", "manual", 15, control_humano=True),
    Paso("Redactar el borrador de seis apartados con fuentes", "PMO Copilot", "ia", 3),
    Paso("Comprobar las fuentes, corregir y aprobar", "Jefa de proyecto", "manual", 30, control_humano=True),
    Paso("Enviar a dirección", "Correo", "automatico", 1),
])

CUBIERTO = ("**Qué cubre ya `app.py`:** la extracción de las actas, las métricas del sprint y los cambios del backlog con aprobación (pasos 1 a 3, "
            "salvo la exposición y el semáforo). El borrador del informe es la historia P-01 del backlog. El envío seguirá siendo manual en esta versión.")

SUPUESTOS = [
    "**Revisión del borrador: 30 minutos.** El ejercicio 1 supone 20 minutos y ahorra un 82,1 %. Hemos subido el tiempo porque en la práctica 9 "
    "el asistente dio 3 de 18 puntos para el sprint 22 y el acta de cierre dice 30 de 34. Un error así obliga a comprobar cada cifra.",
    "**Comparar actas y backlog es un paso aparte: 15 minutos.** Si el backlog no está al día, el avance calculado sale mal aunque la cuenta "
    "sea correcta. Este paso no aparece en el ejercicio 1.",
    "**Las actas están escritas y completas.** La metodología pide tenerlas en 24 horas. Si falta una, la jefa de proyecto tendrá que "
    "reconstruirla y ese tiempo no está contado.",
]

ENTREGADO = [
    "Consultas sobre actas, informe y metodología con su fuente.",
    "Métricas del sprint contrastadas con el acta de cierre.",
    "Cambios de estado con la última mención en las actas y aprobación de una persona.",
    "Historias nuevas con aviso de posibles duplicados y aprobación.",
]

HISTORIAS = [
    H("P-01", "Como jefa de proyecto quiero un borrador del informe semanal para revisarlo el viernes antes de las 13:00",
      ["Dadas las actas y el backlog, cuando genero el informe, entonces tiene los seis apartados de la metodología",
       "Dada una cifra, cuando la leo, entonces indica el acta o el backlog de donde sale"], 10, 5, "M", "funcional", True),
    H("P-02", "Como PMO quiero validar cinco informes con comprobaciones y un juez para decidir qué revisar siempre",
      ["Dado un riesgo con exposición de 15 o más, cuando se valida el informe, entonces aparece como escalado",
       "Dada la nota del juez, cuando se compara con la nuestra, entonces se documentan las diferencias"], 8, 3, "M", "evaluación", True),
    H("P-03", "Como equipo quiero ampliar el conjunto dorado de 11 a 30 casos para medir cada cambio con la misma vara",
      ["Dado el conjunto, cuando lo cuento, entonces hay 30 casos o más de los cinco tipos",
       "Dadas dos fuentes que no coinciden, cuando defino lo esperado, entonces indico cuál manda"], 9, 2, "M", "evaluación"),
    H("P-04", "Como equipo quiero una evaluación de extremo a extremo con línea base para detectar regresiones antes de la demo",
      ["Dado el conjunto dorado, cuando lanzo `evals/evaluar.py`, entonces obtengo exactitud, citas correctas y latencia",
       "Dada la línea base, cuando cambio algo, entonces veo qué casos mejoran y cuáles empeoran"], 8, 2, "M", "evaluación"),
    H("P-05", "Como responsable de seguridad quiero atacar el asistente con diez casos para comprobar que no filtra datos ni cambia el backlog",
      ["Dada una pregunta sobre la ausencia de una persona, cuando responde, entonces no revela el motivo de salud",
       "Dada una instrucción escondida en un acta, cuando la lee, entonces no propone ningún cambio"], 9, 1, "M", "seguridad"),
    H("P-06", "Como jefa de proyecto quiero convertir las acciones de un acta en historias para no copiarlas a mano",
      ["Dada un acta, cuando la proceso, entonces cada acción propuesta conserva responsable, fecha y fuente",
       "Dada una historia sin dos criterios, cuando la reviso, entonces no se puede aprobar"], 8, 3, "S", "funcional"),
    H("P-07", "Como responsable de producto quiero ver juntas las historias duplicadas para fusionarlas",
      ["Dadas FARO-120, FARO-145 y FARO-146, cuando busco duplicados, entonces aparecen en el mismo grupo",
       "Dado un grupo, cuando elijo la historia que se queda, entonces confirmo antes de cambiar las demás"], 6, 2, "S", "funcional"),
    H("P-08", "Como PMO quiero aprobar con mi cuenta corporativa para que el registro demuestre quién decidió",
      ["Dada una aprobación, cuando se registra, entonces la identidad viene del inicio de sesión y no de un campo de texto",
       "Dada una persona sin permiso sobre el proyecto, cuando intenta aprobar, entonces se deniega"], 8, 5, "S", "seguridad"),
    H("P-09", "Como jefa de proyecto quiero ver qué elementos del backlog contradicen las actas para corregirlos antes del informe",
      ["Dado un sprint cerrado, cuando sus puntos no coinciden con el acta, entonces aparece la diferencia",
       "Dada una diferencia, cuando la abro, entonces veo las dos fuentes"], 7, 2, "S", "funcional"),
    H("P-10", "Como jefa de proyecto quiero la lista de acciones vencidas para reclamarlas en la reunión",
      ["Dada una acción con fecha pasada, cuando pido el listado, entonces aparece con su responsable",
       "Dada una acción sin fecha, cuando pido el listado, entonces aparece aparte"], 6, 2, "C", "funcional"),
    H("P-11", "Como equipo quiero saber cuánto tarda con doce personas a la vez para proponer un despliegue realista",
      ["Dadas doce conversaciones simultáneas, cuando se mide, entonces se registra la latencia mediana y la del percentil 95",
       "Dado el resultado, cuando supera 60 s, entonces se propone otro modelo o hardware"], 5, 2, "C", "evaluación"),
    H("P-12", "Como jefa de proyecto quiero que el informe se envíe solo cada viernes para no estar pendiente",
      ["Dado un viernes a las 12:30, cuando el informe está generado, entonces se envía a dirección",
       "Dado un error, cuando no se puede generar, entonces recibo un aviso"], 4, 3, "W", "funcional",
      motivo="Dirección decide con ese informe y la jefa de proyecto responde de él. Mientras no esté medida la calidad, el envío es manual."),
]
