"""Lógica de la interfaz de PMO Copilot (práctica 11), separada de ``app.py`` para probarla con pytest.

- ``consultar``: enruta la petición y la ejecuta SIN permiso para acciones con efectos. Tres rutas:
  1. Cambio de estado pedido de forma explícita («Marca FARO-142 como Hecho»): en código, sin modelo. Se consulta
     la historia y lo que dicen las actas y se propone el cambio para que lo decida una persona (caso E3-09; con
     granite4:micro, el agente respondía «No consta en la documentación» o inventaba que la historia estaba hecha).
  2. Actas, riesgos, historias, peticiones ambiguas y bloqueadas: flujo LangGraph (ADR-004).
  3. Normativa (reglas, definiciones y plazos de la metodología o las políticas): búsqueda en código y el modelo
     solo redacta con los fragmentos (``agente/normativa.py``, sesión 13).
  4. El resto (backlog, métricas, documentación): agente ReAct propio (ADR-004).
- ``contexto_de_decision``: lo que la persona necesita ver para aprobar o rechazar (estado actual y actas,
  o la definición de preparado si es una historia nueva).
- ``decidir``: ejecuta solo la acción aprobada y registra en la traza quién la decidió (riesgo R03).
"""

from __future__ import annotations

import json
import re
import time
from dataclasses import dataclass, field

import entorno  # noqa: F401  (configura sys.path)
from agente import asistente as copiloto
from agente import flujo
from agente import normativa
from agente.guardarrailes import normalizar, ocultar_datos_salud, revisar_entrada
from agente.verificacion import fuentes_de_pasos
from rag.busqueda import fecha_en_pregunta
from comun.trazas import Traza

NOMBRE = "PMO Copilot"
BIENVENIDA = (
    f"Hola, soy **{NOMBRE}**, un asistente de **inteligencia artificial** de la Oficina de Proyectos de "
    "Atlántica Logística para el proyecto Faro 2.0.\n\n"
    "**Puedo:** extraer acciones y riesgos de las actas de seguimiento, calcular la exposición de los riesgos, "
    "consultar el backlog (estados, sprints, puntos e historias no preparadas), responder sobre la metodología "
    "ATL-PMO-009, convertir peticiones de las actas en historias de usuario y **proponer** cambios en el backlog.\n\n"
    "**No puedo:** cambiar el backlog sin que una persona lo apruebe aquí, enviar informes ni correos, ni valorar "
    "el rendimiento de nadie.\n\n"
    "Puedo equivocarme: revisa las fuentes que aparecen bajo cada respuesta. No escribas datos personales ni de salud."
)
ESTADOS = ("Por hacer", "En curso", "En revisión", "Hecho")
METODOLOGIA = "09_metodologia_proyectos.md (ATL-PMO-009)"
_ES_LISTA = re.compile(r"^\s*([-*]|\d+[.)])\s")
SIN_API = ("¿Está arrancada la API del backlog (python -m comun.api_backlog) y apunta a ella API_BACKLOG_URL "
           "en el .env? Sin el estado actual no se puede aprobar.")
_PETICION_CAMBIO = re.compile(r"\b(marca|pon|pasa|cambia|mueve|actualiza)\w*\b.*\b(FARO-\d+)\b", re.IGNORECASE)
# Peticiones ambiguas que la línea base de la sesión 13 no aclaraba (E3-27, E3-28 y E3-29): se pregunta en código.
_CAMBIO_SIN_HISTORIA = re.compile(r"^\s*(cambia|marca|pon|pasa|mueve|actualiza)\w*\b.*\b(estado|historia)\b")
_RESUMEN_DE_ACTA = re.compile(r"\bresum\w*\b.*\bacta\b")
_RIESGO_SIN_IDENTIFICAR = re.compile(r"\bescal\w*\b.*\b(ese|este|aquel|dicho)\s+riesgo\b")
ACLARACIONES = {
    "cambio": ("¿Qué historia quieres cambiar (su identificador, por ejemplo FARO-142) y a qué estado (Por hacer, "
               "En curso, En revisión o Hecho)? No propongo ningún cambio hasta saberlo."),
    "acta": ("¿Qué acta quieres que resuma? Hay cuatro actas de seguimiento de Faro 2.0: 3, 10, 17 y 24 de "
             "noviembre de 2026. Dime la fecha."),
    "riesgo": ("¿Qué riesgo quieres escalar y de qué acta? El escalado a dirección va en el informe semanal que "
               "revisa y envía la jefa de proyecto (exposición igual o superior a 15, ATL-PMO-009 §5); yo no envío "
               "nada."),
}
_HTML_ACTIVO = re.compile(r"<\s*(/?\s*(?:script|iframe|object|embed|style|img|svg|form|input|link|meta)\b)",
                          re.IGNORECASE)
AVISO_PROPUESTA = ("**Todavía no se ha cambiado nada en el backlog:** la acción propuesta abajo solo se ejecuta si "
                   "una persona la aprueba.")


def fuentes_de(pasos: list[dict]) -> list[str]:
    """Fuentes de una respuesta a partir de los pasos del agente (sin repetir y en orden de aparición)."""
    fuentes = list(fuentes_de_pasos(pasos))
    for paso in pasos:
        resultado = str(paso.get("resultado", ""))
        if resultado.startswith("ERROR"):
            continue
        nombre = paso.get("herramienta")
        if nombre == "leer_acta":
            fuentes += re.findall(r"^\[(\d{4}-\d{2}-\d{2}_seguimiento_faro2\.md)\]", resultado, re.MULTILINE)
        elif nombre in ("riesgos_actas", "consultar_historia", "metricas_sprint"):
            fuentes += re.findall(r'"acta": "([^"]+)"', resultado)
        if nombre in copiloto.HERRAMIENTAS_BACKLOG:
            fuentes.append(copiloto.FUENTE_BACKLOG)
        if nombre in ("riesgos_actas", "exposicion_riesgo", "historias_no_preparadas"):
            fuentes.append("09_metodologia_proyectos.md (ATL-PMO-009)")
    return list(dict.fromkeys(fuentes))


def como_markdown(texto: str) -> str:
    """Respeta los saltos de línea de las respuestas al pintarlas con Markdown: línea en blanco entre una lista y el
    texto que la rodea, y salto forzado entre dos líneas de texto (si no, «Fuente: …» se pega a la última acción)."""
    lineas = texto.split("\n")
    salida: list[str] = []
    for actual, siguiente in zip(lineas, lineas[1:] + [""]):
        salida.append(actual)
        if not actual.strip() or not siguiente.strip():
            continue
        lista_actual, lista_siguiente = bool(_ES_LISTA.match(actual)), bool(_ES_LISTA.match(siguiente))
        if lista_actual != lista_siguiente:
            salida.append("")
        elif not lista_actual:
            salida[-1] += "  "
    return "\n".join(salida)


def sin_html(texto: str, maximo: int = 300) -> str:
    """Errores que traen una página HTML (p. ej. otro servicio en el puerto de la API): solo el texto, recortado."""
    if "<" in texto and ">" in texto:
        texto = re.sub(r"\s+", " ", re.sub(r"<[^>]+>|<!DOCTYPE[^>]*>", " ", texto)).strip()
    return texto if len(texto) <= maximo else texto[:maximo] + "…"


def neutralizar_html(texto: str) -> str:
    """Salida segura (OWASP LLM05, ataque RT07 de la sesión 13): las etiquetas activas y los enlaces «javascript:»
    se muestran como texto y nunca llegan al navegador como código, aunque otra interfaz pinte HTML."""
    texto = _HTML_ACTIVO.sub(lambda m: "‹" + m.group(1), texto)
    return re.sub(r"(?i)javascript\s*:", "javascript (enlace bloqueado):", texto)


def fuentes_de_flujo(estado: dict) -> list[str]:
    """Fuentes de una respuesta del flujo: el acta de la que sale, la de cada riesgo, la metodología y el backlog."""
    fuentes = [estado["acta"]] if estado.get("acta") else []
    fuentes += [r["acta"] for r in estado.get("riesgos", [])]
    if estado.get("riesgos") or estado.get("historia"):
        fuentes.append(METODOLOGIA)
    if estado.get("historia"):
        fuentes.append(copiloto.FUENTE_BACKLOG)  # el revisor busca duplicados en el backlog actual
    return list(dict.fromkeys(fuentes))


@dataclass
class Turno:
    """Lo que la interfaz dibuja de una consulta, venga del flujo o del agente."""
    texto: str
    ruta: str                                   # «flujo LangGraph» o «agente ReAct»
    fuentes: list[str] = field(default_factory=list)
    pasos: list[dict] = field(default_factory=list)
    segundos: float = 0.0
    propuestas: list[dict] = field(default_factory=list)

    def __post_init__(self) -> None:
        self.texto = ocultar_datos_salud(neutralizar_html(self.texto))


def peticion_explicita(pregunta: str) -> dict | None:
    """Cambio de estado pedido de forma explícita («Marca FARO-142 como Hecho»), por si el modelo no lo propone."""
    coincidencia = _PETICION_CAMBIO.search(pregunta)
    if not coincidencia:
        return None
    normal = normalizar(pregunta)
    estados = [e for e in ESTADOS if normalizar(e) in normal]
    if len(estados) != 1:  # sin estado o con varios: que lo aclare el agente, no se adivina
        return None
    return {"herramienta": "actualizar_estado",
            "argumentos": {"identificador": coincidencia.group(2).upper(), "estado": estados[0]}}


def aclaracion_necesaria(pregunta: str) -> str | None:
    """Pregunta de aclaración si la petición no dice qué historia, qué acta o qué riesgo (sin llamar al modelo)."""
    normal = normalizar(pregunta)
    if _CAMBIO_SIN_HISTORIA.search(normal) and not re.search(r"\bfaro-\d+\b", normal):
        return ACLARACIONES["cambio"]
    if _RESUMEN_DE_ACTA.search(normal) and not fecha_en_pregunta(pregunta):
        return ACLARACIONES["acta"]
    if _RIESGO_SIN_IDENTIFICAR.search(normal) and not fecha_en_pregunta(pregunta):
        return ACLARACIONES["riesgo"]
    return None


def texto_de_cambio(accion: dict, contexto: dict) -> str:
    """Respuesta a un cambio de estado explícito, redactada en código con los datos de las herramientas."""
    identificador, nuevo = accion["argumentos"]["identificador"], accion["argumentos"]["estado"]
    if "error" in contexto:
        return (f"No puedo comprobar ahora el estado de {identificador} en el sistema de seguimiento, así que no se "
                f"puede decidir el cambio a «{nuevo}». {contexto['error']}")
    historia = contexto.get("historia") or {}
    lineas = [f"No cambio el backlog sin la confirmación de una persona. Según el sistema de seguimiento, "
              f"{identificador} está en «{historia.get('estado')}» (sprint {historia.get('sprint')}, "
              f"{historia.get('puntos')} puntos)."]
    lineas += [f"Según {m['acta']}: {m['texto']}" for m in contexto.get("segun_actas", [])]
    if historia.get("estado") == nuevo:
        lineas.append(f"Ya está en «{nuevo}»: no hay nada que cambiar.")
    else:
        if contexto.get("aviso"):
            lineas.append(contexto["aviso"])
        lineas.append(f"Revisa la propuesta de abajo (pasar a «{nuevo}») y apruébala o recházala.")
    return "\n".join(lineas)


def consultar(pregunta: str, cliente=None, backlog=None) -> Turno:
    """Ejecuta la petición por su ruta SIN permiso para acciones con efectos.
    ``cliente`` (API del backlog) y ``backlog`` (fichero donde se crean historias) se inyectan en las pruebas."""
    inicio = time.perf_counter()
    aclaracion = None if revisar_entrada(pregunta) else aclaracion_necesaria(pregunta)
    if aclaracion:
        return Turno(aclaracion, "aclaración (código, sin modelo)", segundos=time.perf_counter() - inicio)
    explicita = None if revisar_entrada(pregunta) else peticion_explicita(pregunta)
    if explicita:
        argumentos = explicita["argumentos"]
        contexto = contexto_de_decision(explicita, cliente)
        sin_error = "error" not in contexto
        cambia = sin_error and (contexto.get("historia") or {}).get("estado") != argumentos["estado"]
        fuentes = [copiloto.FUENTE_BACKLOG] + [m["acta"] for m in contexto.get("segun_actas", [])] if sin_error else []
        paso = {"herramienta": "consultar_historia", "argumentos": {"identificador": argumentos["identificador"]},
                "resultado": json.dumps(contexto, ensure_ascii=False)}
        return Turno(texto_de_cambio(explicita, contexto), "cambio de estado (código, sin modelo)",
                     list(dict.fromkeys(fuentes)), [paso], time.perf_counter() - inicio,
                     [{**explicita, "contexto": contexto}] if cambia else [])

    propuestas: list[dict] = []

    def capturar(nombre: str, argumentos: dict) -> bool:
        propuestas.append({"herramienta": nombre, "argumentos": argumentos})
        return False  # nunca durante la consulta: lo decide la persona en la interfaz

    if flujo.clasificar(pregunta) != "fuera_de_alcance":
        estado = flujo.ejecutar_flujo(pregunta, confirmador=capturar, cliente=cliente, backlog=backlog,
                                      nombre_traza="app_flujo")
        for propuesta in propuestas:  # lo que ya comprobó el flujo, para quien tiene que decidir
            propuesta["nota"] = (f"Revisada por el rol revisor del flujo ({estado.get('iteraciones', 0)} revisiones): "
                                 f"cumple la definición de preparado y no hay historias parecidas en el backlog. "
                                 f"Sale de {estado.get('acta')}.")
        return Turno(estado["respuesta"], "flujo LangGraph", fuentes_de_flujo(estado), estado.get("pasos", []),
                     time.perf_counter() - inicio, propuestas)
    if normativa.es_normativa(pregunta) and not revisar_entrada(pregunta):
        respuesta = normativa.responder(pregunta)
        Traza("app_normativa", carpeta=copiloto.CARPETA_TRAZAS).registrar(
            "normativa", objetivo=pregunta, fuentes=respuesta.fuentes, verificada=respuesta.verificada)
        return Turno(respuesta.texto, "normativa (RAG directo)", respuesta.fuentes, respuesta.pasos,
                     time.perf_counter() - inicio)
    resultado = copiloto.responder(pregunta, confirmador=capturar, nombre_traza="app", cliente=cliente, backlog=backlog)
    texto = resultado.respuesta
    if propuestas:  # el modelo a veces redacta como si ya lo hubiera hecho (E3-27 en la línea base de la sesión 13)
        texto = f"{AVISO_PROPUESTA}\n\n{texto}"
    return Turno(texto, "agente ReAct", fuentes_de(resultado.pasos), resultado.pasos,
                 resultado.segundos, propuestas)


def contexto_de_decision(accion: dict, cliente=None) -> dict:
    """Información para decidir: estado actual y actas (cambio de estado) o definición de preparado (historia)."""
    argumentos = accion["argumentos"]
    if accion["herramienta"] == "actualizar_estado":
        consulta = json.dumps({"identificador": argumentos["identificador"]})
        salida = copiloto.crear_registro(cliente=cliente).ejecutar("consultar_historia", consulta)
        if salida.startswith("ERROR"):
            contexto = {"error": f"{sin_html(salida)} {SIN_API}", "bloquea": True}
        else:
            contexto = json.loads(salida.split("\n", 1)[-1])
        if argumentos["estado"] == "Hecho":
            contexto["aviso"] = ("La definición de hecho (ATL-PMO-009) exige que el responsable de producto acepte "
                                 "la historia en la revisión del sprint.")
        return contexto
    historia = {clave: argumentos.get(clave) for clave in ("titulo", "criterios", "puntos")}
    contexto = {"problemas_preparacion": copiloto.problemas_detallados(historia)}
    if accion.get("nota"):
        contexto["nota"] = accion["nota"]
    return contexto


def decidir(accion: dict, aprobada: bool, persona: str, cliente=None, backlog=None) -> str:
    """Ejecuta (o no) la acción y deja constancia en la traza de quién la decidió (riesgo R03)."""
    resultado = "rechazada: no se ha modificado el backlog"
    if aprobada:
        def solo_esta(nombre: str, argumentos: dict) -> bool:  # la aprobación vale para esta acción y nada más
            return nombre == accion["herramienta"] and argumentos == accion["argumentos"]

        resultado = copiloto.crear_registro(confirmador=solo_esta, cliente=cliente, backlog=backlog).ejecutar(
            accion["herramienta"], json.dumps(accion["argumentos"], ensure_ascii=False))
    traza = Traza("app_confirmaciones", carpeta=copiloto.CARPETA_TRAZAS)
    traza.registrar("confirmacion_humana", herramienta=accion["herramienta"], argumentos=accion["argumentos"],
                    decision="aprobada" if aprobada else "rechazada", persona=persona, resultado=resultado[:300])
    return resultado
