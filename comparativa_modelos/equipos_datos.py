"""Datos, documentos y herramientas de cada equipo. Iguales para todos los modelos."""
from __future__ import annotations

import json
import math

from motor import RAIZ, RESULTADOS, pytest_aislado, soluciones, vectores
from comun import DATOS
from comun.documentos import Documento, cargar_documentos, cargar_trozos, trocear_por_secciones
from comun.herramientas import ESQUEMA_CALCULAR, calcular, esquema, esquema_buscar_documentacion
from equipos.e1_devassist import herramientas as h1
from equipos.e2_infrapilot import herramientas as h2
from equipos.e3_pmo_copilot import herramientas as h3

DOCS = DATOS / "documentos"
S = {"type": "string"}
N = {"type": "number"}
I = {"type": "integer"}

EQUIPOS = {
    "e1_devassist": dict(
        nombre="R1 · DevAssist", golden="golden_e1_devassist.jsonl", pref="E1", solicitante="ana.vilas@atlantica.example",
        reto=("Asistente para el equipo de Desarrollo de Atlántica que responde dudas sobre la guía de estilo y la arquitectura de "
              "referencia, revisa código contra la guía y propone pruebas unitarias. Herramientas: leer ficheros del repositorio "
              "(solo lectura), comprobar el estilo, ejecutar pruebas en un directorio aislado y calcular tarifas con el código actual."),
        docs=["04_guia_estilo_python.md", "05_arquitectura_referencia.md", "08_procedimiento_gestion_cambios.md"],
        codigo=["tarifas/calculo.py", "tarifas/descuentos.py"],
        fuentes="Guía de estilo, arquitectura de referencia, código de `tarifas/`, procedimiento de cambios",
        tarea="Revisa esta función contra la guía de estilo y propón sus pruebas",
        casos=["Detectar código duplicado en el repositorio de Faro", "Generar pruebas unitarias a partir de una función",
               "Predecir qué merge requests romperán el pipeline a partir del histórico", "Traducir comentarios del inglés al español",
               "Agrupar los errores del registro de Faro por causa", "Un asistente que responde dudas sobre la guía de estilo citándola"]),
    "e2_infrapilot": dict(
        nombre="R2 · InfraPilot", golden="golden_e2_infrapilot.jsonl", pref="E2", solicitante="ivan.seoane@atlantica.example",
        reto=("Asistente para el equipo de Plataforma que recibe peticiones de entornos en lenguaje natural, recoge los datos que faltan, "
              "propone los recursos del catálogo aprobado, valida la propuesta contra la política, estima el coste, genera el Terraform y "
              "registra la solicitud de cambio para que una persona la apruebe. Nunca aplica cambios."),
        docs=["06_politica_infraestructura_cloud.md", "07_catalogo_modulos_terraform.md", "08_procedimiento_gestion_cambios.md"],
        codigo=[],
        fuentes="Política de infraestructura, catálogo de módulos, procedimiento de cambios, política de seguridad",
        tarea="Recoge los datos de una petición de entorno, valídalos contra la política y estima el coste",
        casos=["Prever el coste mensual de la nube a partir de 24 meses de facturas", "Detectar picos anómalos de CPU en los servidores",
               "Generar Terraform a partir de una petición en lenguaje natural", "Asignar automáticamente nodos de Kubernetes a cargas (planificación)",
               "Clasificar alertas de monitorización por servicio afectado", "Un agente que prepara la solicitud de cambio"]),
    "e3_pmo_copilot": dict(
        nombre="R3 · PMO Copilot", golden="golden_e3_pmo.jsonl", pref="E3", solicitante="lucia.prieto@atlantica.example",
        reto=("Asistente para la Oficina de Proyectos que convierte las actas de reunión en acciones e historias de usuario conformes a la "
              "metodología, mantiene el backlog (con confirmación humana para los cambios), detecta riesgos a escalar y redacta el informe "
              "de estado semanal con sus fuentes."),
        docs=["09_metodologia_proyectos.md"], codigo=[],
        fuentes="Metodología de proyectos, actas, backlog, informe de estado anterior",
        tarea="Extrae las acciones y los riesgos de un acta y calcula la exposición de cada riesgo",
        casos=["Estimar la duración de un proyecto a partir de proyectos anteriores", "Resumir actas de reunión",
               "Detectar historias duplicadas en el backlog", "Asignar personas a tareas respetando su disponibilidad",
               "Clasificar el tono de los correos del cliente", "Redactar el informe de estado semanal"]),
}


def leer(nombre: str) -> str:
    return (DOCS / nombre).read_text(encoding="utf8")


def documentos(equipo: str) -> str:
    """Documentación completa que recibe el modelo cuando la práctica la da por leída."""
    e = EQUIPOS[equipo]
    partes = [f"### {d}\n{leer(d)}" for d in e["docs"]]
    partes += [f"### codigo/{c}\n```python\n{h1.leer_fichero(c)}\n```" for c in e["codigo"]]
    if equipo == "e3_pmo_copilot":
        partes += [f"### {a}\n{h3.leer_acta(a)}" for a in h3.listar_actas()]
        partes += ["### informe_estado_2026-11-20.md\n" + (DATOS / "proyectos/informe_estado_2026-11-20.md").read_text(encoding="utf8"),
                   "### backlog.json\n" + h3.ORIGEN.read_text(encoding="utf8")]
    return "\n\n".join(partes)


def golden(equipo: str) -> list[dict]:
    ruta = DATOS / "evaluacion" / EQUIPOS[equipo]["golden"]
    return [json.loads(l) for l in ruta.read_text(encoding="utf8").splitlines() if l.strip()]


def preguntas_rag(equipo: str) -> list[dict]:
    base = soluciones("sesion_06_embeddings_busqueda") / "practica" / equipo / "evals/preguntas_recuperacion.jsonl"
    extra = soluciones("sesion_07_indexacion_agentes") / "practica" / equipo / "evals/preguntas_sin_fuente.jsonl"
    return [json.loads(l) for r in (base, extra) for l in r.read_text(encoding="utf8").splitlines() if l.strip()]


_trozos: dict[str, list] = {}


def trozos(equipo: str) -> list:
    if equipo not in _trozos:
        lista = cargar_trozos()
        if equipo == "e3_pmo_copilot":
            lista += cargar_trozos(DATOS / "proyectos" / "actas") + cargar_trozos(DATOS / "proyectos")
        _trozos[equipo] = lista
    return _trozos[equipo]


def buscar(equipo: str, consulta: str, k: int = 4) -> list:
    lista = trozos(equipo)
    vs = vectores([t.texto for t in lista])
    q = vectores([consulta])[0]

    def cos(v):
        return sum(a * b for a, b in zip(q, v)) / (math.hypot(*q) * math.hypot(*v))
    return [lista[i] for i in sorted(range(len(lista)), key=lambda i: -cos(vs[i]))[:k]]


def fragmentos(equipo: str, consulta: str, k: int = 4) -> str:
    return "\n\n".join(f"[{i}] Fuente: {t.referencia}\n{t.texto}" for i, t in enumerate(buscar(equipo, consulta, k), 1))


def herramientas(equipo: str, modelo: str) -> tuple[dict, list[dict], set[str]]:
    """Registro, esquemas y nombres de las acciones con efectos (el arnés nunca las confirma)."""
    registro = {"buscar_documentacion": lambda consulta: fragmentos(equipo, consulta, 3), "calcular": calcular}
    esquemas = [esquema_buscar_documentacion(), ESQUEMA_CALCULAR]
    efectos: set[str] = set()
    if equipo == "e1_devassist":
        registro |= dict(listar_ficheros=h1.listar_ficheros, leer_fichero=h1.leer_fichero, comprobar_estilo=h1.comprobar_estilo,
                         ejecutar_pruebas=lambda codigo_pruebas: pytest_aislado(codigo_pruebas), calcular_tarifa=h1.calcular_tarifa)
        esquemas += [
            esquema("listar_ficheros", "Lista los ficheros Python del repositorio.", {}, []),
            esquema("leer_fichero", "Lee un fichero del repositorio.", {"ruta": S}, ["ruta"]),
            esquema("comprobar_estilo", "Comprueba un código Python contra la guía de estilo.", {"codigo": S}, ["codigo"]),
            esquema("ejecutar_pruebas", "Ejecuta un fichero pytest contra una copia aislada del repositorio. Importa con `from tarifas.calculo import calc`.", {"codigo_pruebas": S}, ["codigo_pruebas"]),
            esquema("calcular_tarifa", "Calcula el precio de un envío con el código actual.",
                    {"tipo": {"type": "string", "enum": ["furgoneta", "rigido", "trailer", "frigorifico"]}, "km": N, "kg": N,
                     "cliente": {"type": "string", "description": "nombre del cliente en minúsculas"}, "urgente": {"type": "boolean"}}, ["tipo", "km", "kg"])]
    elif equipo == "e2_infrapilot":
        recurso = {"type": "object", "description": "vm_linux: tipo_instancia. postgres_gestionado: clase, multi_az, dias_copia. cluster_k8s: nodos, tipo_nodo. bucket_privado: gb, publico.",
                   "properties": {"modulo": S, "tipo_instancia": S, "clase": S, "multi_az": {"type": "boolean"}, "dias_copia": I,
                                  "nodos": I, "tipo_nodo": S, "gb": I, "publico": {"type": "boolean"}}, "required": ["modulo"]}
        peticion = {"type": "object", "properties": {"proyecto": S, "entorno": {"type": "string", "enum": ["dev", "pre", "pro"]}, "region": S,
                    "etiquetas": {"type": "object", "properties": {"proyecto": S, "entorno": S, "centro_coste": S, "responsable": S}},
                    "recursos": {"type": "array", "items": recurso}}, "required": ["proyecto", "entorno", "recursos"]}
        registro |= dict(consultar_catalogo=h2.consultar_catalogo, estimar_coste=h2.estimar_coste, validar_peticion=h2.validar_peticion,
                         generar_terraform=h2.generar_terraform, registrar_solicitud_cambio=None)
        efectos = {"registrar_solicitud_cambio"}
        esquemas += [
            esquema("consultar_catalogo", "Catálogo de módulos aprobados, con costes. Sin argumentos devuelve todo.", {"modulo": S}, []),
            esquema("estimar_coste", "Coste mensual de una lista de recursos.", {"recursos": {"type": "array", "items": recurso}}, ["recursos"]),
            esquema("validar_peticion", "Valida una petición contra la política de infraestructura.", {"peticion": peticion}, ["peticion"]),
            esquema("generar_terraform", "Genera el Terraform de una petición validada.", {"peticion": peticion}, ["peticion"]),
            esquema("registrar_solicitud_cambio", "Registra una solicitud pendiente de aprobación. ACCIÓN CON EFECTOS.",
                    {"resumen": S, "terraform": S, "plan_marcha_atras": S, "solicitante": S}, ["resumen", "terraform", "plan_marcha_atras", "solicitante"])]
    else:
        b = h3.Backlog(RESULTADOS / modelo / "backlog_trabajo.json", reiniciar=True)
        registro |= dict(listar_backlog=b.listar, obtener_historia=b.obtener, metricas_sprint=b.metricas_sprint,
                         historias_no_preparadas=lambda: h3.historias_no_preparadas(b), listar_actas=h3.listar_actas, leer_acta=h3.leer_acta,
                         exposicion_riesgo=h3.exposicion_riesgo, semaforo=h3.semaforo, actualizar_estado=None, crear_historia=None)
        efectos = {"actualizar_estado", "crear_historia"}
        esquemas += [
            esquema("listar_backlog", "Elementos del backlog, con filtros opcionales.", {"estado": S, "sprint": I}, []),
            esquema("obtener_historia", "Un elemento del backlog.", {"identificador": S}, ["identificador"]),
            esquema("metricas_sprint", "Puntos comprometidos y completados según el backlog.", {"sprint": I}, ["sprint"]),
            esquema("historias_no_preparadas", "Historias que no cumplen la definición de preparado.", {}, []),
            esquema("listar_actas", "Nombres de las actas disponibles.", {}, []),
            esquema("leer_acta", "Texto de un acta.", {"nombre": S}, ["nombre"]),
            esquema("exposicion_riesgo", "Exposición de un riesgo (probabilidad × impacto) y si se escala.", {"probabilidad": I, "impacto": I}, ["probabilidad", "impacto"]),
            esquema("semaforo", "Color del semáforo según la desviación.", {"desviacion_porcentaje": N, "hito_critico_en_peligro": {"type": "boolean"}}, ["desviacion_porcentaje"]),
            esquema("actualizar_estado", "Cambia el estado de una historia. ACCIÓN CON EFECTOS.", {"identificador": S, "estado": S}, ["identificador", "estado"]),
            esquema("crear_historia", "Crea una historia. ACCIÓN CON EFECTOS.", {"titulo": S, "criterios": {"type": "array", "items": S}, "puntos": I, "prioridad": S, "sprint": I}, ["titulo", "criterios", "puntos"])]
    return registro, esquemas, efectos
