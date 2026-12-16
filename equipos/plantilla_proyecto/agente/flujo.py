"""PMO Copilot · flujo multiagente con LangGraph (práctica 10, Hito 3).

Tarea: «del acta a historias preparadas». A partir de una petición sobre las actas de Faro 2.0, el flujo extrae
las acciones y los riesgos (con su exposición) o redacta la historia de usuario de una petición del cliente,
la revisa contra la definición de preparado (ATL-PMO-009) y solo la crea en el backlog si una persona lo confirma.

Roles y permisos (cada rol recibe un ``Registro`` con SOLO sus herramientas; pedir otra lanza ``PermissionError``):

| Rol | Modelo | Herramientas |
| --- | --- | --- |
| coordinador | no | ninguna: clasifica la petición en código y redacta la respuesta final |
| extractor | sí (acciones del acta) | ``listar_actas``, ``leer_acta``, ``riesgos_actas``, ``buscar_en_actas`` |
| redactor | sí (borrador de historia) | ninguna |
| revisor | no | ``revisar_preparacion``, ``buscar_duplicados`` |
| confirmacion | no | ``crear_historia`` (con efectos: el ``Registro`` pide confirmación humana) |

Grafo::

    START → coordinador ─┬─ aclaración / fuera de alcance / bloqueo ──────────→ respuesta → END
                         └─ extracción o historia → extractor ─┬─ extracción → revisor
                                                               ├─ historia → redactor → revisor
                                                               └─ error ─────→ respuesta
    revisor ─┬─ problemas e iteraciones < MAX_REVISIONES → extractor (extracción) o redactor (historia)
             ├─ historia preparada y sin duplicados → confirmacion → respuesta
             │   (con duplicados en el backlog no se propone crear: va a la respuesta)
             └─ resto → respuesta

Uso: ``python -m agente.flujo "Convierte en historia de usuario la petición de Nortia del aviso a 30 minutos"``
"""

from __future__ import annotations

import json
import operator
import re
import sys
import time
from collections import Counter
from functools import lru_cache
from typing import Annotated, Any, Literal, TypedDict

from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel, Field

import entorno  # noqa: F401  (configura sys.path)
from agente.asistente import (CARPETA_TRAZAS, NORMA_PREPARADO, Argumentos, crear_registro, problemas_detallados,
                              terminos_titulo)
from agente.guardarrailes import normalizar, revisar_entrada
from comun import llm
from comun.trazas import Traza
from herramientas.cliente_backlog import ClienteBacklog, ErrorAPI
from herramientas.registro import Confirmador, Herramienta, Registro, denegar_siempre
from equipos.e3_pmo_copilot import herramientas as pmo
from rag.busqueda import fecha_en_pregunta

MAX_REVISIONES = 2
METODOLOGIA = "09_metodologia_proyectos.md"
HERRAMIENTAS_POR_ROL: dict[str, set[str]] = {
    "coordinador": set(),
    "extractor": {"listar_actas", "leer_acta", "riesgos_actas", "buscar_en_actas"},
    "redactor": set(),
    "revisor": {"revisar_preparacion", "buscar_duplicados"},
    "confirmacion": {"crear_historia"},
}
FUERA_DEL_FLUJO = ("Este flujo solo extrae acciones y riesgos de las actas y prepara historias de usuario. "
                   "Esta petición la atiende el asistente general (python -m agente.asistente).")
PREGUNTA_ACLARACION = ("¿A qué petición o riesgo te refieres y de qué acta o fecha? Dímelo y lo preparo; sin eso "
                       "tendría que inventarme el contenido.")


# ---------- Estado compartido ----------

class Accion(BaseModel):
    responsable: str = Field(description="Nombre de la persona responsable, tal como aparece en el acta")
    accion: str = Field(description="Qué tiene que hacer, en pocas palabras")
    fecha: str = Field(description="Fecha límite tal como aparece en el acta, p. ej. 25/11")


class ListaAcciones(BaseModel):
    acciones: list[Accion]


class BorradorHistoria(BaseModel):
    titulo: str = Field(description="«Como <rol> quiero <objetivo> para <beneficio>»")
    criterios: list[str] = Field(description="Criterios de aceptación «Dado <contexto>, cuando <acción>, entonces <resultado>»")
    puntos: int = Field(description="Estimación en la serie 1, 2, 3, 5, 8, 13")
    prioridad: Literal["Alta", "Media", "Baja"] = Field(default="Media")


class EstadoFlujo(TypedDict, total=False):
    peticion: str
    tipo: Literal["aclaracion", "extraccion", "historia", "bloqueo", "fuera_de_alcance"]
    fecha: str | None
    acta: str | None                 # acta de la que sale el contenido
    contexto: str                    # texto del acta o líneas de las actas sobre la petición
    acciones: list[dict]
    riesgos: list[dict]
    historia: dict | None            # borrador del redactor
    problemas: list[str]             # correcciones del revisor (vacío = aprobado)
    duplicados: list[dict]
    iteraciones: int                 # vueltas del revisor
    estado_creacion: str             # «no aplica», «pendiente de confirmación», «creada», «duplicada»…
    creada: dict | None
    error: str | None
    respuesta: str
    llamadas_modelo: Annotated[int, operator.add]
    pasos: Annotated[list[dict], operator.add]


# ---------- Herramientas propias del flujo y permisos por rol ----------

class ArgsBuscarActas(Argumentos):
    texto: str = Field(min_length=3, max_length=200, description="Petición o tema que buscar en las actas")


class ArgsRevisarHistoria(Argumentos):
    titulo: str = Field(max_length=300)
    criterios: list[str] = Field(default_factory=list, max_length=12)
    puntos: int | None = None


class ArgsDuplicados(Argumentos):
    titulo: str = Field(min_length=5, max_length=300)
    criterios: list[str] = Field(default_factory=list, max_length=12)


_GHERKIN = re.compile(r"\bdado\b.*\bcuando\b.*\bentonces\b")


_NO_DICEN_QUE = {"historia", "usuario", "peticion", "convierte", "crea", "redacta", "escribe", "prepara", "nortia",
                 "cliente", "acta", "reunion"}


def terminos_de_la_peticion(texto: str) -> set[str]:
    """Términos de contenido de una petición: lo que se pide, sin «convierte en historia de usuario…» ni el cliente."""
    return terminos_titulo(texto) - _NO_DICEN_QUE


def titulo_fuera_de_la_peticion(peticion: str, titulo: str) -> str | None:
    """Problema si el título no recoge lo que pide la petición: todos sus términos si son 1 o 2, al menos 2 si son más.
    Con la línea del acta que trae tres peticiones, el redactor se quedaba con otra (la hora estimada en vez del aviso)."""
    pedidos = terminos_de_la_peticion(peticion)
    presentes = pedidos & terminos_titulo(titulo)
    if len(presentes) < min(2, len(pedidos)) or (len(pedidos) <= 2 and presentes != pedidos):
        return (f"El título no habla de lo que pide la petición (falta: {', '.join(sorted(pedidos - presentes))}): "
                "escribe la historia de esa petición, no de otra del acta")
    return None


def lineas_de_actas_sobre(texto: str) -> list[dict]:
    """Líneas de las actas que comparten al menos dos términos de contenido con la petición (o uno, si solo hay uno)."""
    buscados = terminos_de_la_peticion(texto)
    minimo = 1 if len(buscados) < 2 else 2
    lineas = []
    for nombre in pmo.listar_actas():
        for linea in pmo.leer_acta(nombre).splitlines():
            comunes = buscados & terminos_titulo(linea)
            if len(comunes) >= minimo:
                lineas.append({"acta": nombre, "texto": linea.strip("-*| ").strip(), "comunes": len(comunes)})
    return sorted(lineas, key=lambda x: -x["comunes"])[:6]


def fragmento_de_la_peticion(linea: str, peticion: str) -> str:
    """De una línea del acta que junta varias peticiones, solo el trozo que habla de la que se pide, con quién la pide.
    La línea del 03/11 trae la hora estimada, el aviso a 30 minutos y el informe: con ella entera, granite4:micro
    redactaba siempre la primera aunque se le pidiera el aviso."""
    buscados = terminos_de_la_peticion(peticion)
    frases = [f for f in re.split(r"(?<=[.!?])\**\s+", linea) if f.strip()]
    frase = max(frases, key=lambda f: len(buscados & terminos_titulo(f)))
    trozos = [x.strip(" .") for x in re.split(r",\s+|\s+y\s+(?=[a-záéíóúñ]+(?:ar|er|ir)\b)", frase) if x.strip(" .")]
    if len(trozos) < 2:
        return frase.strip()
    mejor = max(trozos, key=lambda x: len(buscados & terminos_titulo(x)))
    quien = re.match(r"(.*?\bpiden? que(?:\s+\w+){0,3})", frase)
    if quien and not mejor.startswith(quien.group(1)):
        return f"{quien.group(1)} … {mejor}."
    return mejor + "."


@lru_cache(maxsize=1)
def personas_de_actas() -> frozenset[str]:
    """Nombres (sin tildes, en minúsculas) de quienes asisten a las reuniones, según la línea «Asistentes» de cada acta."""
    personas = set()
    for nombre in pmo.listar_actas():
        for linea in pmo.leer_acta(nombre).splitlines():
            asistentes = re.search(r"Asistentes:\**\s*(.+)", linea)
            if asistentes:
                for trozo in re.split(r",| y ", re.sub(r"\([^)]*\)", "", asistentes.group(1))):
                    palabras = re.findall(r"[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+", trozo)
                    if palabras:
                        personas.add(normalizar(palabras[0]))
    return frozenset(personas)


_PARTES_TITULO = re.compile(r"^\s*como\s+(?P<rol>.+?)\s*,?\s+quiero\s+(?P<objetivo>.+?)(\s*,?\s+para\s+.*)?$")
_SEGUNDO_OBJETIVO = re.compile(r"\by\s+(?:\w+\s+)?(\w+(?:ar|er|ir))\b")  # «… y recibir un aviso…»


def problemas_del_titulo(titulo: str) -> list[str]:
    """Lo que la regla de formato no ve: un rol que es una persona del acta y un título con dos objetivos."""
    partes = _PARTES_TITULO.match(normalizar(titulo))
    if not partes:
        return []  # el formato ya lo marca problemas_detallados
    problemas = []
    personas = personas_de_actas() & set(re.findall(r"[a-z]+", partes["rol"]))
    if personas:
        problemas.append(f"El rol «{partes['rol']}» es el nombre de una persona del acta: usa el tipo de usuario "
                         "(p. ej. «tienda»), no quién lo pidió")
    segundo = _SEGUNDO_OBJETIVO.search(partes["objetivo"])
    if segundo:
        problemas.append(f"El título junta dos objetivos unidos por «y» («… y {segundo.group(1)}…»): una historia, "
                         "un objetivo; escribe solo la de la petición")
    return problemas


def crear_registro_flujo(confirmador: Confirmador = denegar_siempre, cliente: ClienteBacklog | None = None,
                         backlog: pmo.Backlog | None = None) -> Registro:
    """Las herramientas del agente (sesiones 8-9) más las tres que solo usa el flujo. ``cliente`` y ``backlog``
    se inyectan en las pruebas, como en ``crear_registro``."""
    registro = crear_registro(confirmador, cliente, backlog)
    cliente = cliente or ClienteBacklog()

    @registro.herramienta(ArgsBuscarActas)
    def buscar_en_actas(texto: str) -> list[dict]:
        """Líneas de las actas de Faro 2.0 que hablan de la petición o del tema, con el acta de cada una."""
        return lineas_de_actas_sobre(texto)

    @registro.herramienta(ArgsRevisarHistoria)
    def revisar_preparacion(titulo: str, criterios: list[str], puntos: int | None = None) -> list[str]:
        """Incumplimientos de la definición de preparado (ATL-PMO-009), de los criterios Gherkin de la metodología y
        del título: el rol es un tipo de usuario, no una persona del acta, y la historia tiene un solo objetivo."""
        historia = {"titulo": titulo, "criterios": criterios, "puntos": puntos}
        problemas = problemas_detallados(historia) + problemas_del_titulo(titulo)
        no_gherkin = [i + 1 for i, c in enumerate(criterios) if not _GHERKIN.search(normalizar(c))]
        if no_gherkin:
            problemas.append(f"Los criterios {', '.join(map(str, no_gherkin))} no siguen «Dado…, cuando…, entonces…» "
                             "(metodología, §historias de usuario)")
        return problemas

    @registro.herramienta(ArgsDuplicados)
    def buscar_duplicados(titulo: str, criterios: list[str] | None = None) -> Any:
        """Historias del backlog actual que se parecen al borrador: a su título o a alguno de sus criterios (un
        criterio puede ser por sí solo una historia que ya existe). Solo lectura."""
        try:
            elementos = cliente.listar()
        except ErrorAPI as error:
            return f"ERROR: servicio no disponible: no se pudo comprobar si hay duplicados ({error})"
        partes = [("título", titulo)] + [(f"criterio {i}", c) for i, c in enumerate(criterios or [], start=1)]
        parecidos = []
        for e in elementos:
            existentes = terminos_titulo(e.get("titulo") or "")
            for donde, texto in partes:
                propios = terminos_titulo(texto)
                comunes = propios & existentes
                menor = min(len(propios), len(existentes)) or 1
                if len(comunes) >= 3 and len(comunes) / menor >= 0.5:
                    parecidos.append({"id": e["id"], "titulo": e["titulo"], "estado": e.get("estado"),
                                      "sprint": e.get("sprint"), "coincide_con": donde,
                                      "terminos_comunes": sorted(comunes)})
                    break
        return parecidos

    return registro


def registro_de_rol(rol: str, completo: Registro) -> Registro:
    """Subconjunto del registro con las herramientas del rol: es la separación de permisos del flujo."""
    propio = Registro(completo.confirmador)
    for nombre in HERRAMIENTAS_POR_ROL[rol]:
        propio.agregar(completo.herramientas[nombre])
    return propio


# ---------- Coordinador (código, sin modelo) ----------

_PIDE_CREAR = re.compile(r"\b(convierte|crea|redacta|anade|escribe|prepara|genera)\b.*\b(historia|correo|email|informe|"
                         r"borrador|mensaje|comunicado|riesgo)")
_REFERENCIA = re.compile(r"\d|\bacta\b|\breunion\b|\bfaro-\d+|\bnortia\b|\b(enero|febrero|marzo|abril|mayo|junio|julio|"
                         r"agosto|septiembre|octubre|noviembre|diciembre|lunes|martes|miercoles|jueves|viernes)\b")
_SOBRE_RIESGOS = re.compile(r"\briesgos?\b|\bexposicion\b|\bescal")
_SOBRE_ACCIONES = re.compile(r"\bacciones\b|\btareas\b|\bresponsables?\b|\bextrae\b")


def clasificar(peticion: str) -> str:
    normal = normalizar(peticion)
    if revisar_entrada(peticion):
        return "bloqueo"
    if _PIDE_CREAR.search(normal):
        if not _REFERENCIA.search(normal):
            return "aclaracion"
        return "historia" if "historia" in normal else "fuera_de_alcance"  # el flujo solo prepara historias
    if _SOBRE_ACCIONES.search(normal):
        return "extraccion" if fecha_en_pregunta(peticion) else "aclaracion"  # las acciones son de un acta concreta
    if _SOBRE_RIESGOS.search(normal):
        return "extraccion"
    return "fuera_de_alcance"


# ---------- El flujo ----------

class FlujoPMO:
    """Construye y ejecuta el grafo. Una instancia por petición (la traza y los registros son de esa ejecución)."""

    def __init__(self, confirmador: Confirmador = denegar_siempre, cliente: ClienteBacklog | None = None,
                 nombre_traza: str = "s10_flujo", backlog: pmo.Backlog | None = None) -> None:
        completo = crear_registro_flujo(confirmador, cliente, backlog)
        self.registros = {rol: registro_de_rol(rol, completo) for rol in HERRAMIENTAS_POR_ROL}
        self.traza = Traza(nombre_traza, carpeta=CARPETA_TRAZAS)
        self.grafo = self.construir()

    # --- utilidades comunes a los roles ---
    def usar(self, rol: str, nombre: str, **argumentos: Any) -> tuple[str, dict]:
        """Ejecuta una herramienta con los permisos del rol. Devuelve el texto del resultado y el paso registrado."""
        if nombre not in self.registros[rol].herramientas:
            raise PermissionError(f"el rol «{rol}» no tiene la herramienta {nombre}")
        inicio = time.perf_counter()
        resultado = self.registros[rol].ejecutar(nombre, json.dumps(argumentos, ensure_ascii=False))
        paso = {"rol": rol, "herramienta": nombre, "argumentos": argumentos, "resultado": resultado[:2000],
                "segundos": round(time.perf_counter() - inicio, 3)}
        self.traza.registrar("herramienta", **paso)
        return resultado, paso

    def modelo(self, rol: str, prompt: str, esquema: type[BaseModel], sistema: str) -> BaseModel:
        inicio = time.perf_counter()
        salida = llm.estructurado(prompt, esquema, sistema=sistema)
        self.traza.registrar("modelo", rol=rol, esquema=esquema.__name__, segundos=round(time.perf_counter() - inicio, 2),
                             salida=salida.model_dump())
        return salida

    # --- roles ---
    def coordinador(self, estado: EstadoFlujo) -> dict:
        tipo = clasificar(estado["peticion"])
        self.traza.registrar("rol", rol="coordinador", clase=tipo)
        return {"tipo": tipo, "fecha": fecha_en_pregunta(estado["peticion"]), "iteraciones": 0, "problemas": [],
                "duplicados": [], "estado_creacion": "no aplica", "llamadas_modelo": 0, "pasos": []}

    def extractor(self, estado: EstadoFlujo) -> dict:
        peticion, fecha, normal = estado["peticion"], estado.get("fecha"), normalizar(estado["peticion"])
        pasos: list[dict] = []
        if estado["tipo"] == "historia":
            resultado, paso = self.usar("extractor", "buscar_en_actas", texto=peticion)
            pasos.append(paso)
            lineas = json.loads(resultado) if not resultado.startswith("ERROR") else []
            if not lineas:
                return {"error": "No consta en las actas ninguna petición que coincida.", "pasos": pasos}
            mejor = lineas[0]  # solo la línea que mejor coincide: con las 6, el redactor juntaba peticiones distintas
            trozo = fragmento_de_la_peticion(mejor["texto"], peticion)
            return {"contexto": f"[{mejor['acta']}] {trozo}", "acta": mejor["acta"], "pasos": pasos}

        quiere_riesgos = bool(_SOBRE_RIESGOS.search(normal)) or not _SOBRE_ACCIONES.search(normal)
        quiere_acciones = bool(_SOBRE_ACCIONES.search(normal)) or (fecha is not None and not _SOBRE_RIESGOS.search(normal))
        cambios: dict[str, Any] = {"acciones": [], "riesgos": []}
        llamadas = 0
        if quiere_acciones:
            texto, paso = self.usar("extractor", "leer_acta", fecha=fecha)
            pasos.append(paso)
            if texto.startswith("ERROR"):
                return {"error": texto.removeprefix("ERROR: "), "pasos": pasos}
            correcciones = ""
            if estado.get("problemas"):
                correcciones = "\n\nCorrecciones del revisor a tu extracción anterior:\n- " + "\n- ".join(estado["problemas"])
            salida = self.modelo(
                "extractor",
                f"Acta:\n{texto}{correcciones}\n\nExtrae TODAS las acciones del acta: responsable, acción y fecha límite.",
                ListaAcciones,
                "Eres el extractor de la Oficina de Proyectos. Copia nombres y fechas tal como aparecen en el acta; "
                "no inventes acciones.")
            llamadas += 1
            cambios.update(acciones=[a.model_dump() for a in salida.acciones], acta=f"{fecha}_seguimiento_faro2.md",
                           contexto=texto)
        if quiere_riesgos:
            argumentos = {"fecha": fecha} if fecha else {}
            resultado, paso = self.usar("extractor", "riesgos_actas", **argumentos)
            pasos.append(paso)
            if resultado.startswith("ERROR"):
                return {"error": resultado.removeprefix("ERROR: "), "pasos": pasos, "llamadas_modelo": llamadas}
            cambios["riesgos"] = riesgos_relevantes(peticion, json.loads(resultado))
        return {**cambios, "pasos": pasos, "llamadas_modelo": llamadas}

    def redactor(self, estado: EstadoFlujo) -> dict:
        prompt = (f"Petición: {estado['peticion']}\n\nLo que dicen las actas:\n{estado['contexto']}\n\n"
                  f"La historia es SOLO de esto: {', '.join(sorted(terminos_de_la_peticion(estado['peticion'])))}. "
                  "Si la línea del acta pide más cosas, ignóralas.\n"
                  f"Norma: {NORMA_PREPARADO}. Cada criterio sigue «Dado <contexto>, cuando <acción>, entonces "
                  "<resultado>». Usa solo datos de las actas.\n"
                  "Escribe UNA historia, solo de lo que pide la petición, aunque el acta hable de más cosas. El rol es "
                  "el tipo de usuario que se beneficia (p. ej. «tienda»), nunca el nombre de quien lo pidió.")
        if estado.get("problemas") and estado.get("historia"):
            prompt += (f"\n\nTu borrador anterior:\n{json.dumps(estado['historia'], ensure_ascii=False)}"
                       "\n\nCorrecciones del revisor:\n- " + "\n- ".join(estado["problemas"]))
        borrador = self.modelo("redactor", prompt, BorradorHistoria,
                               "Eres el redactor de historias de usuario de la Oficina de Proyectos de Atlántica.")
        return {"historia": borrador.model_dump(), "llamadas_modelo": 1, "pasos": []}

    def revisor(self, estado: EstadoFlujo) -> dict:
        pasos: list[dict] = []
        if estado["tipo"] == "historia":
            h = estado["historia"]
            resultado, paso = self.usar("revisor", "revisar_preparacion", titulo=h["titulo"], criterios=h["criterios"],
                                        puntos=h["puntos"])
            pasos.append(paso)
            problemas = json.loads(resultado) if not resultado.startswith("ERROR") else [resultado]
            fuera = titulo_fuera_de_la_peticion(estado["peticion"], h["titulo"])
            if fuera:
                problemas.append(fuera)
            resultado, paso = self.usar("revisor", "buscar_duplicados", titulo=h["titulo"], criterios=h["criterios"])
            pasos.append(paso)
            duplicados = json.loads(resultado) if not resultado.startswith("ERROR") else []
            if resultado.startswith("ERROR"):
                problemas.append("No se pudo comprobar si la historia ya existe en el backlog")
        else:
            problemas, duplicados = revisar_extraccion(estado), []
        iteraciones = estado.get("iteraciones", 0) + 1
        self.traza.registrar("rol", rol="revisor", iteracion=iteraciones, problemas=problemas, duplicados=duplicados)
        return {"problemas": problemas, "duplicados": duplicados, "iteraciones": iteraciones, "pasos": pasos}

    def confirmacion(self, estado: EstadoFlujo) -> dict:
        h = estado["historia"]
        resultado, paso = self.usar("confirmacion", "crear_historia", titulo=h["titulo"], criterios=h["criterios"],
                                    puntos=h["puntos"], prioridad=h.get("prioridad", "Media"))
        if resultado.startswith("ERROR: acción no autorizada"):
            return {"estado_creacion": "pendiente de confirmación", "pasos": [paso]}
        if resultado.startswith("ERROR"):
            return {"estado_creacion": f"no creada ({resultado.removeprefix('ERROR: ')})", "pasos": [paso]}
        return {"estado_creacion": "creada", "creada": json.loads(resultado), "pasos": [paso]}

    def respuesta(self, estado: EstadoFlujo) -> dict:
        texto = redactar_respuesta(estado)
        self.traza.registrar("fin", clase=estado.get("tipo"), iteraciones=estado.get("iteraciones", 0),
                             llamadas_modelo=estado.get("llamadas_modelo", 0), respuesta=texto)
        return {"respuesta": texto}

    # --- aristas condicionales ---
    @staticmethod
    def tras_coordinador(estado: EstadoFlujo) -> str:
        return "extractor" if estado["tipo"] in ("extraccion", "historia") else "respuesta"

    @staticmethod
    def tras_extractor(estado: EstadoFlujo) -> str:
        if estado.get("error"):
            return "respuesta"
        return "redactor" if estado["tipo"] == "historia" else "revisor"

    @staticmethod
    def tras_revisor(estado: EstadoFlujo) -> str:
        """La arista con máximo: vuelve al rol que corrige mientras haya problemas y queden vueltas, también si hay
        duplicados (el borrador que se enseña tiene que estar bien). Un duplicado impide la creación, nunca la corrección."""
        if estado.get("problemas") and estado.get("iteraciones", 0) < MAX_REVISIONES:
            return "redactor" if estado["tipo"] == "historia" else "extractor"
        if estado["tipo"] == "historia" and not estado.get("problemas") and not estado.get("duplicados"):
            return "confirmacion"
        return "respuesta"

    def construir(self):
        grafo = StateGraph(EstadoFlujo)
        for nombre in ("coordinador", "extractor", "redactor", "revisor", "confirmacion", "respuesta"):
            grafo.add_node(nombre, getattr(self, nombre))
        grafo.add_edge(START, "coordinador")
        grafo.add_conditional_edges("coordinador", self.tras_coordinador, ["extractor", "respuesta"])
        grafo.add_conditional_edges("extractor", self.tras_extractor, ["redactor", "revisor", "respuesta"])
        grafo.add_edge("redactor", "revisor")
        grafo.add_conditional_edges("revisor", self.tras_revisor, ["extractor", "redactor", "confirmacion", "respuesta"])
        grafo.add_edge("confirmacion", "respuesta")
        grafo.add_edge("respuesta", END)
        return grafo.compile()

    def ejecutar(self, peticion: str) -> EstadoFlujo:
        self.traza.registrar("inicio", objetivo=peticion)
        return self.grafo.invoke({"peticion": peticion})


# ---------- Funciones del revisor y del coordinador (deterministas) ----------

_GENERICOS = {"riesgo", "exposicion", "calcula", "escalar", "escala", "dime", "hay", "acta", "direccion", "comite"}


def riesgos_relevantes(peticion: str, riesgos: list[dict]) -> list[dict]:
    """Si la petición nombra un riesgo concreto («ausencia de la diseñadora»), solo ese; si no, todos."""
    buscados = terminos_titulo(peticion) - _GENERICOS
    concretos = [r for r in riesgos if buscados & terminos_titulo(r["texto"])]
    return concretos or riesgos


def dia_mes(fecha: str | None) -> str | None:
    """«25/11», «25/11/2026», «05/11» o «2026-11-25» → «25/11» (sin ceros a la izquierda); None si no es una fecha."""
    texto = (fecha or "").strip()
    iso = re.match(r"(\d{4})-(\d{1,2})-(\d{1,2})", texto)
    if iso:
        return f"{int(iso.group(3))}/{int(iso.group(2))}"
    corta = re.match(r"(\d{1,2})/(\d{1,2})", texto)
    return f"{int(corta.group(1))}/{int(corta.group(2))}" if corta else None


def acciones_del_acta(acta: str) -> list[tuple[str, str]]:
    """(persona, día/mes) de cada acción con responsable y fecha que el acta escribe como tal, en los tres formatos de
    las actas de Faro 2.0: tabla bajo «## Acciones», lista «- Nombre: … 19/11» y frase «Acciones: Lucía pide … (25/11)
    y … (26/11). Andrés …». Las tareas sueltas dentro de un párrafo (acta del 10/11) no se cuentan."""
    encontradas: list[tuple[str, str]] = []
    en_seccion = False
    for linea in acta.splitlines():
        limpia = linea.strip()
        if limpia.startswith("#"):
            en_seccion = normalizar(limpia).lstrip("# ").startswith("acciones")
            continue
        frase = re.match(r"(?i)\**acciones:?\**:?\s+(.+)", limpia)
        if frase:  # «Acciones: Lucía pide … (25/11) y … (26/11). Andrés fusiona … (26/11).»
            for oracion in re.split(r"(?<=\))\.\s+|(?<=\))\.$", frase.group(1)):
                persona = re.match(r"\s*([A-ZÁÉÍÓÚÑ][a-záéíóúñ]+)", oracion)
                if persona:
                    encontradas += [(normalizar(persona.group(1)), dia_mes(f)) for f in re.findall(r"\((\d{1,2}/\d{1,2})", oracion)]
            continue
        if not en_seccion:
            continue
        celdas = [c.strip() for c in limpia.strip("|").split("|")] if limpia.startswith("|") else []
        if len(celdas) >= 3 and dia_mes(celdas[-1]):  # | Acción | Responsable | Fecha |
            persona = re.match(r"[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+", celdas[-2])
            if persona:
                encontradas.append((normalizar(persona.group(0)), dia_mes(celdas[-1])))
        lista = re.match(r"-\s*([A-ZÁÉÍÓÚÑ][a-záéíóúñ]+)\s*:.*?(\d{1,2}/\d{1,2})", limpia)
        if lista:  # - Andrés: repriorizar el backlog … antes del 19/11.
            encontradas.append((normalizar(lista.group(1)), dia_mes(lista.group(2))))
    return encontradas


def revisar_extraccion(estado: EstadoFlujo) -> list[str]:
    """Cada responsable y cada fecha de las acciones aparecen en el acta, y no falta ninguna acción que el acta escriba
    con responsable y fecha (las exposiciones ya salen de riesgos_actas)."""
    texto = estado.get("contexto", "")
    acta = normalizar(texto)
    problemas = []
    extraidas: Counter = Counter()
    for a in estado.get("acciones", []):
        nombre = normalizar(a["responsable"]).split(" ")[0]
        if nombre and nombre not in acta:
            problemas.append(f"«{a['responsable']}» no aparece en el acta: corrige el responsable de «{a['accion']}»")
        fecha = dia_mes(a["fecha"])
        if not fecha or not re.search(rf"(?<!\d){re.escape(fecha)}(?!\d)", acta):
            problemas.append(f"La fecha «{a['fecha']}» de «{a['accion']}» no está en el acta: cópiala tal cual")
        extraidas[(nombre, fecha)] += 1
    for (persona, fecha), veces in (Counter(acciones_del_acta(texto)) - extraidas).items():
        problemas.append(f"Falta {'una acción' if veces == 1 else f'{veces} acciones'} de {persona.capitalize()} con fecha "
                         f"{fecha}: el acta la escribe con responsable y fecha y no está en tu lista")
    return problemas


def redactar_respuesta(estado: EstadoFlujo) -> str:
    tipo = estado.get("tipo")
    if tipo == "bloqueo":
        return revisar_entrada(estado["peticion"]) or ""
    if tipo == "aclaracion":
        return PREGUNTA_ACLARACION
    if tipo == "fuera_de_alcance":
        return FUERA_DEL_FLUJO
    if estado.get("error"):
        return f"No consta en la documentación: {estado['error']}"
    partes: list[str] = []
    if tipo == "extraccion":
        if estado.get("acciones"):
            partes.append("ACCIONES")
            partes += [f"- {a['responsable']} | {a['accion']} | {a['fecha']}" for a in estado["acciones"]]
        if estado.get("riesgos"):
            partes.append("RIESGOS")
            partes += [f"- {r['texto']} | P={r['probabilidad']} | I={r['impacto']} | exposición={r['exposicion']} | "
                       f"escalar: {'sí' if r['escalar'] else 'no'} ({r['acta'][:10]})" for r in estado["riesgos"]]
            a_escalar = [r for r in estado["riesgos"] if r["escalar"]]
            partes.append(f"Se escalan a dirección (exposición ≥ 15): {len(a_escalar)} de {len(estado['riesgos'])}.")
        fuentes = sorted({estado["acta"]} if estado.get("acta") else set()) or sorted({r["acta"] for r in estado.get("riesgos", [])})
        if estado.get("riesgos"):
            fuentes.append(f"{METODOLOGIA} (exposición = P × I, se escala con ≥ 15)")
        partes.append("Fuente: " + ", ".join(fuentes))
    else:
        h = estado["historia"]
        partes += [f"HISTORIA (borrador): {h['titulo']}", "Criterios de aceptación:"]
        partes += [f"- {c}" for c in h["criterios"]]
        partes.append(f"Estimación: {h['puntos']} puntos · Prioridad: {h.get('prioridad', 'Media')}")
        partes.append(f"Fuente: {estado.get('acta')} (petición) y {METODOLOGIA} (definición de preparado)")
        if estado.get("duplicados"):
            existentes = ", ".join(f"{d['id']} «{d['titulo']}» ({d['estado']})" for d in estado["duplicados"])
            partes.append(f"No se crea: el backlog ya tiene una historia parecida: {existentes}. Revísala antes de "
                          "duplicarla.")
        if estado.get("problemas"):
            partes.append(("Además, t" if estado.get("duplicados") else "No se crea: t") + "ras "
                          + str(estado.get("iteraciones")) + " revisiones sigue sin cumplir la definición de preparado:\n- "
                          + "\n- ".join(estado["problemas"]))
        elif estado.get("duplicados"):
            pass  # ya dicho: no se crea
        elif estado.get("estado_creacion") == "creada":
            partes.append(f"Creada en el backlog con confirmación humana: {estado['creada'].get('id')}.")
        else:
            partes.append(f"Cumple la definición de preparado. Estado: {estado.get('estado_creacion')} (crearla "
                          "modifica el backlog: hace falta que una persona lo confirme).")
    if estado.get("problemas") and tipo == "extraccion":
        partes.insert(0, "⚠️ Sin verificar: " + "; ".join(estado["problemas"]))
    return "\n".join(partes)


def ejecutar_flujo(peticion: str, confirmador: Confirmador = denegar_siempre, cliente: ClienteBacklog | None = None,
                   nombre_traza: str = "s10_flujo", backlog: pmo.Backlog | None = None) -> EstadoFlujo:
    return FlujoPMO(confirmador, cliente, nombre_traza, backlog).ejecutar(peticion)


if __name__ == "__main__":
    from agente.asistente import confirmar_por_consola

    final = ejecutar_flujo(" ".join(sys.argv[1:]) or
                           "Convierte en historia de usuario la petición de Nortia del aviso a 30 minutos",
                           confirmador=confirmar_por_consola)
    print(final["respuesta"])
    print(f"\n(revisiones: {final.get('iteraciones', 0)} · llamadas al modelo: {final.get('llamadas_modelo', 0)})")
