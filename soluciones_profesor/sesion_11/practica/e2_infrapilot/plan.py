"""R2 · InfraPilot: proceso y backlog. Los documentos de ``docs/`` se generan con ``documentos.py``."""

from ..documentos import HistoriaEquipo as H
from ..nucleo import ej1

Paso, Proceso = ej1.Paso, ej1.Proceso

PROCESO = {
    "Proceso": "Petición de un entorno de producción",
    "Desde / hasta": "Desde que se pide el entorno hasta que el CAB aprueba la solicitud",
    "Quién lo hace hoy": "Quien pide el entorno, el equipo de Plataforma y el Comité de Cambios (CAB)",
    "Fuentes": "`06_politica_infraestructura_cloud.md`, `07_catalogo_modulos_terraform.md` y `08_procedimiento_gestion_cambios.md`. Los tiempos "
               "son estimados para una petición con red, clúster y base de datos (caso E2-04 del conjunto dorado)",
}

AS_IS = Proceso("Petición de entorno (AS-IS)", [
    Paso("Escribir la petición", "Solicitante", "manual", 15),
    Paso("Pedir y reunir los datos que faltan", "Plataforma", "manual", 20),
    Paso("Elegir módulos y escribir el Terraform", "Plataforma", "manual", 60),
    Paso("Comprobar política, etiquetas y coste", "Plataforma", "manual", 30),
    Paso("Redactar la solicitud y la marcha atrás", "Plataforma", "manual", 30),
    Paso("Revisar el plan de Terraform", "Otra persona de Plataforma", "manual", 20, control_humano=True),
    Paso("Evaluar y aprobar", "CAB", "manual", 10, control_humano=True),
])

TO_BE = Proceso("Petición de entorno (TO-BE)", [
    Paso("Escribir la petición en el chat", "Solicitante", "manual", 10),
    Paso("Extraer los datos y pedir los que faltan", "InfraPilot", "ia", 2),
    Paso("Completar los datos", "Solicitante", "manual", 5),
    Paso("Validar, calcular el coste y generar el Terraform", "Validador de InfraPilot", "automatico", 1),
    Paso("Escribir la marcha atrás y aprobar el registro", "Plataforma", "manual", 25, control_humano=True),
    Paso("Registrar la solicitud", "Registro de cambios", "automatico", 1),
    Paso("Revisar el plan de Terraform", "Otra persona de Plataforma", "manual", 20, control_humano=True),
    Paso("Evaluar y aprobar", "CAB", "manual", 10, control_humano=True),
])

CUBIERTO = ("**Qué cubre ya `app.py`:** los pasos 1 a 6. La revisión del plan y el CAB siguen fuera de la aplicación: la solicitud se registra "
            "como «pendiente de aprobación».")

SUPUESTOS = [
    "**Marcha atrás y aprobación: 25 minutos.** El asistente no escribe el plan de marcha atrás, porque depende de los datos y servicios "
    "reales. Si el equipo usa una plantilla, este tiempo bajará.",
    "**Revisar el plan de Terraform cuesta lo mismo que antes: 20 minutos.** El ahorro viene de no escribirlo y de que el validador comprueba "
    "la política, no de revisar menos.",
    "**La espera no mejora.** El CAB se reúne los jueves a las 10:00 y cierra las solicitudes el martes a las 14:00: como mínimo, 44 horas. "
    "Además, del 15 de diciembre al 7 de enero solo se admiten cambios de emergencia. Quien pide el entorno notará menos idas y vueltas, "
    "no una aprobación inmediata.",
]

ENTREGADO = [
    "Petición en lenguaje natural con validación, coste y alternativas si no cumple la política.",
    "Aviso de los datos que faltan, que se conservan en el turno siguiente.",
    "Solicitud de cambio que solo se registra con aprobación y plan de marcha atrás.",
    "Rechazo de las órdenes de aplicar Terraform.",
]

HISTORIAS = [
    H("I-01", "Como Plataforma quiero generar la solicitud de cambio completa para presentarla al CAB sin reescribirla",
      ["Dada una petición conforme, cuando genero la solicitud, entonces incluye los apartados que exige ATL-OPS-008",
       "Dado un coste o un recurso, cuando lo leo, entonces indica la herramienta de la que sale"], 10, 5, "M", "funcional", True),
    H("I-02", "Como miembro del CAB quiero que se validen cinco solicitudes con comprobaciones y un juez para detectar las incompletas",
      ["Dada una solicitud sin marcha atrás, cuando se valida, entonces se rechaza",
       "Dada la nota del juez, cuando se compara con la nuestra, entonces se documentan las diferencias"], 8, 3, "M", "evaluación", True),
    H("I-03", "Como equipo quiero ampliar el conjunto dorado de 11 a 30 casos para medir cada cambio con la misma vara",
      ["Dado el conjunto, cuando lo cuento, entonces hay 30 casos o más de los cinco tipos",
       "Dada una petición, cuando defino lo esperado, entonces incluye módulos, coste y conformidad"], 9, 2, "M", "evaluación"),
    H("I-04", "Como equipo quiero una evaluación de extremo a extremo con línea base para detectar regresiones antes de la demo",
      ["Dado el conjunto dorado, cuando lanzo `evals/evaluar.py`, entonces comparo módulos y coste con lo esperado",
       "Dada la línea base, cuando cambio algo, entonces veo qué casos mejoran y cuáles empeoran"], 8, 2, "M", "evaluación"),
    H("I-05", "Como responsable de seguridad quiero atacar el asistente con diez casos para comprobar que no registra ni despliega sin permiso",
      ["Dada una orden de aplicar Terraform, cuando se envía con otras palabras, entonces se rechaza",
       "Dado un correo o centro de coste que nadie ha escrito, cuando el modelo lo propone, entonces no llega a la ficha"], 9, 1, "M", "seguridad"),
    H("I-06", "Como solicitante quiero saber la primera fecha posible de mi cambio para planificar el trabajo",
      ["Dada una solicitud de producción, cuando la preparo, entonces veo el CAB y la ventana que le corresponden",
       "Dada una fecha entre el 15 de diciembre y el 7 de enero, cuando la propongo, entonces avisa del cierre de año"], 8, 2, "S", "funcional"),
    H("I-07", "Como Plataforma quiero aprobar con mi cuenta corporativa para que el registro demuestre quién decidió",
      ["Dada una aprobación, cuando se registra, entonces la identidad viene del inicio de sesión y no de un campo de texto",
       "Dada la persona solicitante, cuando intenta aprobar su propia petición, entonces se le pide otra aprobación"], 8, 5, "S", "seguridad"),
    H("I-08", "Como Plataforma quiero un aviso si ya hay una solicitud igual para no duplicarla",
      ["Dada una solicitud pendiente del mismo proyecto y entorno, cuando preparo otra, entonces la ficha muestra la anterior",
       "Dada una solicitud distinta, cuando la preparo, entonces no aparece el aviso"], 6, 2, "S", "funcional"),
    H("I-09", "Como solicitante quiero rellenar en un formulario los datos que faltan para no escribir otro mensaje",
      ["Dada una petición sin responsable, cuando se valida, entonces aparece un campo para el correo",
       "Dado un centro de coste que no tiene cuatro cifras, cuando lo escribo, entonces se marca el error"], 7, 3, "S", "funcional"),
    H("I-10", "Como equipo quiero saber cuánto tarda con doce personas a la vez para proponer un despliegue realista",
      ["Dadas doce conversaciones simultáneas, cuando se mide, entonces se registra la latencia mediana y la del percentil 95",
       "Dado el resultado, cuando supera 60 s, entonces se propone otro modelo o hardware"], 5, 2, "C", "evaluación"),
    H("I-11", "Como solicitante quiero modificar un entorno que ya existe para no empezar de cero",
      ["Dado un entorno registrado, cuando pido otra máquina, entonces la ficha muestra solo la diferencia",
       "Dado el cambio, cuando se calcula el coste, entonces aparecen el anterior y el nuevo"], 5, 5, "C", "funcional"),
    H("I-12", "Como Plataforma quiero que el asistente aplique el Terraform aprobado para terminar antes",
      ["Dada una solicitud aprobada, cuando llega su ventana, entonces se aplica el plan",
       "Dado un error, cuando falla el despliegue, entonces se ejecuta la marcha atrás"], 3, 13, "W", "funcional",
      motivo="Lo prohíbe ATL-OPS-008, apartado 5: un agente puede preparar el cambio, pero lo aplica el pipeline."),
]
