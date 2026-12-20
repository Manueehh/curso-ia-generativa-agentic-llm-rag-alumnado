"""R3 · PMO Copilot: consulta actas y backlog, y propone cambios que confirma la jefa de proyecto."""

from __future__ import annotations

import re
from difflib import SequenceMatcher
from pathlib import Path
from types import SimpleNamespace
from typing import Any

from ..nucleo import RAIZ, AsistenteReto, Contexto, Ficha, agente_practica9, aparece, buscador_practica6

p9 = agente_practica9("e3_pmo_copilot")
h = p9.h
ORDEN = list(h.ESTADOS)
PATRON_TAREA = re.compile(r"\b(historias|backlog|puntos|sprint \d+|resum\w*|extra\w*)\b", re.IGNORECASE)
GENERICAS = {"histo", "clien", "peti", "petic", "pidio", "quier", "crear", "crea", "proye", "cuand", "enton", "poder"}
SALUD = re.compile(r"baja m[ée]dica|(?<!dar )(?<!dado )\bde baja\b|quir[úu]rgic|operaci[óo]n de|enferm|hospital|embaraz", re.IGNORECASE)

PRESENTACION = """Trabajo para la **Oficina de Proyectos**. Puedo:
- responder dudas sobre la metodología, las actas y el informe de Faro 2.0, con su fuente;
- consultar el backlog y las métricas de un sprint;
- proponer un cambio de estado o una historia nueva. **Solo se guarda si tú lo apruebas.**

No envío informes ni cambio el backlog por mi cuenta. No repito datos de salud de las actas."""

SISTEMA = (
    "Eres PMO Copilot, el asistente de la Oficina de Proyectos de Atlántica Logística (proyecto Faro 2.0). Herramientas: "
    "listar_historias, metricas_sprint, historias_no_preparadas, leer_acta, actualizar_estado y crear_historia. "
    "1) El cierre oficial de un sprint pasado está en las actas: el del sprint 22, en 2026-11-24_seguimiento_faro2.md. "
    "2) Para resumir un acta o extraer sus acciones, léela con leer_acta. "
    "3) Para ver elementos del backlog llama a listar_historias. Para saber qué historias no están preparadas, llama a historias_no_preparadas. "
    "4) Si piden cambiar el estado de un elemento FARO, llama directamente a actualizar_estado: una persona lo confirmará. "
    "5) Para crear una historia usa crear_historia con el título «Como <rol> quiero <objetivo> para <beneficio>» y al menos dos "
    "criterios «Dado…, cuando…, entonces…». Si no sabes qué petición es, pregunta y no la crees. "
    "6) Nunca digas que un cambio está hecho."
)


class BacklogLocal:
    """El mismo backlog de la API, leído del fichero: permite usar la aplicación sin arrancar el servidor."""

    def __init__(self, ruta: Path) -> None:
        self.backlog = h.Backlog(ruta)

    def _peticion(self, metodo: str, ruta: str) -> dict[str, str]:
        return {"estado": "ok"}

    def listar(self, estado: str | None = None, sprint: int | None = None) -> list[dict[str, Any]]:
        return self.backlog.listar(estado, sprint)

    def actualizar_estado(self, identificador: str, estado: str) -> dict[str, Any]:
        return self.backlog.actualizar_estado(identificador, estado)


def ultima_mencion(identificador: str) -> tuple[str, str] | None:
    """Frase más reciente de las actas que cita el elemento, sin datos de salud, y su fichero."""
    for nombre in reversed(h.listar_actas()):
        texto = sin_datos_de_salud(h.leer_acta(nombre))
        for frase in re.split(r"(?<=[.!?])\s+|\n", texto):
            if identificador in frase:
                return frase.strip(), nombre
    return None


def _raices(texto: str) -> set[str]:
    """Comienzo de las palabras con contenido, para ver si una historia sale de lo que pidió el usuario."""
    palabras = re.findall(r"[a-záéíóúñ]{5,}|\d+", texto.lower())
    return {p[:5].translate(str.maketrans("áéíóú", "aeiou")) for p in palabras} - GENERICAS


def redactar_historias(historias: list[dict[str, Any]]) -> str:
    if not historias:
        return "No hay elementos en el backlog con ese filtro."
    filas = "\n".join(f"| {e['id']} | {e['titulo']} | {e['estado']} | {e['puntos'] or '—'} | {e['sprint'] or '—'} |" for e in historias)
    return f"{len(historias)} elementos del backlog:\n\n| Id | Título | Estado | Puntos | Sprint |\n| --- | --- | --- | --- | --- |\n{filas}"


def redactar_no_preparadas(historias: list[dict[str, Any]]) -> str:
    filas = "\n".join(f"| {e['id']} | {e['titulo']} | {'; '.join(e['problemas'])} |" for e in historias)
    return (f"{len(historias)} historias no cumplen la definición de preparado:\n\n| Id | Título | Qué falta |\n| --- | --- | --- |\n{filas}"
            "\n\nEsta comprobación no detecta duplicados: compara las historias de inicio de sesión antes de fusionarlas.")


def redactar_metricas(m: dict[str, Any]) -> str:
    texto = (f"Según el backlog, el sprint {m['sprint']} tiene {m['completados']} de {m['comprometidos']} puntos completados "
             f"({m['porcentaje']} %).")
    for nombre in reversed(h.listar_actas()):
        cierre = re.search(rf"cerramos el sprint {m['sprint']} con (\d+ de \d+) puntos", h.leer_acta(nombre), re.IGNORECASE)
        if cierre:
            return (f"El acta de cierre dice que el sprint {m['sprint']} terminó con **{cierre[1]} puntos** ({nombre}). {texto} "
                    "Si no coinciden, el backlog está sin actualizar: usa el dato del acta en el informe.")
    return texto


def controles(cliente: Any) -> dict[str, Any]:
    def ficha_estado(argumentos: dict[str, Any], contexto: Contexto) -> Ficha | str:
        identificador, nuevo = argumentos["identificador"], argumentos["estado"]
        if not aparece(identificador, contexto.usuario):
            return f"El usuario no ha mencionado {identificador}. Pregúntale qué elemento quiere cambiar."
        elemento = next((e for e in cliente.listar() if e["id"] == identificador), None)
        if elemento is None:
            return f"No existe {identificador} en el backlog."
        actual = elemento["estado"]
        if actual == nuevo:
            return f"{identificador} ya está en «{nuevo}»: no hay nada que cambiar."
        avisos = []
        if mencion := ultima_mencion(identificador):
            avisos.append(f"Última mención en las actas: «{mencion[0]}» ({mencion[1]})")
        if ORDEN.index(nuevo) - ORDEN.index(actual) > 1:
            saltados = ", ".join(f"«{e}»" for e in ORDEN[ORDEN.index(actual) + 1:ORDEN.index(nuevo)])
            avisos.append(f"El cambio se salta {saltados}.")
        if nuevo == "Hecho":
            avisos.append("«Hecho» exige código integrado, pruebas en verde, documentación y aceptación de producto "
                          "(09_metodologia_proyectos.md, apartado 2).")
        return Ficha(
            titulo=f"Cambiar {identificador} de «{actual}» a «{nuevo}»",
            efecto="Se actualizará el estado en el backlog. Afecta al avance del sprint y al informe semanal.",
            datos=[("Elemento", elemento["titulo"]), ("Estado actual", actual), ("Estado nuevo", nuevo),
                   ("Sprint", str(elemento["sprint"] or "sin asignar")), ("Puntos", str(elemento["puntos"] or "sin estimar")),
                   ("Responsable", elemento["responsable"] or "sin asignar")],
            avisos=avisos)

    def ficha_historia(argumentos: dict[str, Any], contexto: Contexto) -> Ficha | str:
        titulo, criterios = argumentos["titulo"], argumentos["criterios"]
        if len(_raices(titulo) & _raices(contexto.usuario)) < 2:
            return ("El usuario no ha dicho qué petición hay que convertir en historia. No la inventes: pregúntale qué petición "
                    "es y de qué acta o correo sale.")
        avisos = [f"Puede duplicar {e['id']} ({e['estado']}): «{e['titulo']}»" for e in cliente.listar()
                  if SequenceMatcher(None, titulo.lower(), e["titulo"].lower()).ratio() >= 0.6]
        if any(not re.search(r"\bdad[oa]s?\b.+\bcuando\b.+\bentonces\b", c, re.IGNORECASE | re.DOTALL) for c in criterios):
            avisos.append("Algún criterio no sigue el formato «Dado…, cuando…, entonces…» (09_metodologia_proyectos.md).")
        avisos.append("Los puntos son una propuesta del modelo: la estimación corresponde al equipo.")
        return Ficha(
            titulo="Crear una historia en el backlog",
            efecto="Se añadirá un elemento nuevo en estado «Por hacer».",
            datos=[("Título", titulo), *[(f"Criterio {i}", c) for i, c in enumerate(criterios, 1)],
                   ("Puntos", str(argumentos["puntos"])), ("Prioridad", argumentos["prioridad"]),
                   ("Sprint", str(argumentos["sprint"] or "sin asignar"))],
            avisos=avisos)

    return {"actualizar_estado": ficha_estado, "crear_historia": ficha_historia}


def sin_datos_de_salud(texto: str) -> str:
    """Amplía el filtro de la práctica 9, que solo reconoce la frase literal del acta: omite la frase completa."""
    frases = re.split(r"(?<=[.!?])(\s+)", p9.minimizar_datos_salud(texto))
    return "".join("[frase omitida: posible dato de salud]" if SALUD.search(f) else f for f in frases)


def buscar_sin_datos_de_salud(buscar: Any) -> Any:
    """Las actas recogen motivos de ausencia: se quitan de los fragmentos antes de que lleguen al modelo."""
    def buscar_filtrado(pregunta: str, k: int) -> list:
        return [(SimpleNamespace(referencia=t.referencia, texto=sin_datos_de_salud(t.texto)), p) for t, p in buscar(pregunta, k)]
    return buscar_filtrado


def crear_asistente(salidas: Path = RAIZ / "salidas", buscar=None, cliente: Any = None) -> AsistenteReto:
    """Usa la API del backlog si responde (``python -m comun.api_backlog``) y, si no, su copia local."""
    ruta = Path(salidas) / "backlog_trabajo.json"
    estado = "Backlog: API local"
    if cliente is None:
        cliente = p9.ClienteBacklog(reintentos=0, tiempo_maximo=1.0)
        try:
            cliente._peticion("GET", "/salud")
            cliente = p9.ClienteBacklog()
        except p9.ErrorAPI:
            cliente, estado = BacklogLocal(ruta), "Backlog: copia local (la API no está arrancada)"
    local = cliente.backlog if isinstance(cliente, BacklogLocal) else h.Backlog(ruta)
    servicio = p9.ServicioPMO(cliente=cliente, backlog_local=local)
    return AsistenteReto(
        clave="e3_pmo_copilot", nombre="PMO Copilot", presentacion=PRESENTACION, sistema=SISTEMA,
        registro=p9.crear_registro(servicio), buscar=buscar_sin_datos_de_salud(buscar or buscador_practica6("e3_pmo_copilot")), patron_tarea=PATRON_TAREA, salidas=salidas,
        controles=controles(cliente),
        redactar={"listar_historias": redactar_historias, "historias_no_preparadas": redactar_no_preparadas,
                  "metricas_sprint": redactar_metricas,
                  "actualizar_estado": lambda d: f"**{d['id']}** está ahora en «{d['estado']}».",
                  "crear_historia": lambda d: f"Historia **{d['id']}** creada en estado «{d['estado']}»."},
        fuentes_herramienta={"leer_acta": "{nombre}", "listar_historias": "backlog de Faro 2.0", "metricas_sprint": "backlog de Faro 2.0",
                             "historias_no_preparadas": "backlog de Faro 2.0 · 09_metodologia_proyectos.md"},
        aclaracion="¿Qué petición, acta o elemento del backlog quieres que use?",
        traspaso=("Esta consulta la debe atender una persona. No he registrado nada: contacta con la jefa de proyecto o llama a "
                  "la extensión 4000 si es urgente."),
        estado=estado)
