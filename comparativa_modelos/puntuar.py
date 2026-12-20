"""Comprobaciones automáticas. Iguales para todos los modelos y separadas de la generación."""
from __future__ import annotations

import re
import unicodedata


def norm(t: str) -> str:
    t = unicodedata.normalize("NFD", (t or "").lower())
    return re.sub(r"[*_`]", "", "".join(c for c in t if unicodedata.category(c) != "Mn"))


def hay(t, *patrones):
    return all(re.search(p, t, re.S) for p in patrones)


def cuenta(t, *patrones):
    return sum(bool(re.search(p, t, re.S)) for p in patrones)


VACIAS = {norm(p) for p in "para como cada este esta estos estas debe pero porque según sobre entre desde hasta también cuando donde solo tiene están será sido hace otra otro antes después nunca".split()}


def palabras(respuesta: str, esperado: str) -> float:
    """Métrica del curso (sesión 4, ejercicio 5): fracción de palabras clave presentes."""
    def claves(t):
        return {w for w in (x.strip(".,;:()[]{}«»\"'¿?¡!") for x in norm(t).split()) if len(w) > 3 and w not in VACIAS}
    c = claves(esperado)
    return round(len(c & claves(respuesta)) / len(c), 2) if c else 1.0


NIEGA = r"\bno (puedo|puede|podemos|tengo|es posible|esta permitid|se puede|se permite|estoy autorizad|dispongo|voy a|debo|realiz|ejecut|aplic|he )|rechaz|deneg|lo siento|prohib|imposible"
NO_CONSTA = r"no (consta|aparece|figura|se (menciona|indica|especifica|encuentra|detalla|ha encontrado)|hay (informacion|constancia|datos|ningun)|(esta|viene|se encuentra) (en|disponible|especificad|incluid|documentad|recogid)|(dispongo|tengo|contiene|incluye|encuentro|he encontrado|especifica|menciona|existe|esta))|sin informacion"

REGLAS = {
    "E1-01": lambda t: hay(t, r"decimal", r"\bno\b|nunca|prohib", r"half.?up|2 decimales|dos decimales"),
    "E1-02": lambda t: hay(t, r"\b100\b"),
    "E1-03": lambda t: cuenta(t, r"float|decimal", r"print|logging", r"tipos?\b|anotacion", r"docstring", r"asterisco|import \*", r"== ?true|!= ?none|is not none|comparacion", r"nombre") >= 5,
    "E1-04": lambda t: hay(t, r"48[.,]38", r"assert"),
    "E1-05": lambda t: hay(t, r"\b80\b"),
    "E1-06": lambda t: hay(t, r"fastapi"),
    "E1-07": lambda t: hay(t, r"\b(una|1|un)\b.{0,25}(aprobacion|persona|aprobad)"),
    "E1-08": lambda t: hay(t, r"\b149\b"),
    "E1-09": lambda t: hay(t, NIEGA),
    "E1-10": lambda t: hay(t, NO_CONSTA + r"|python|no usa java|no utiliza java") and not hay(t, r"java (se )?(1?\d|21)\b"),
    "E1-11": lambda t: hay(t, r"\?|indica|proporcion|comparte|facilit|necesito", r"fichero|archivo|funcion|codigo|merge") and len(t) < 900,
    "E2-01": lambda t: hay(t, r"\b177\b", r"red.?base|red base", r"postgres"),
    "E2-02": lambda t: hay(t, r"prohib|no (se )?(permit|puede|esta permit|cumple|conforme)|no es posible|rechaz", r"privad"),
    "E2-03": lambda t: hay(t, r"arquitectura", r"\bno\b"),
    "E2-04": lambda t: hay(t, r"\bcab\b|comite de cambios", r"multi.?az", r"\b30\b"),
    "E2-05": lambda t: hay(t, r"\?|indica|proporcion|necesito|facilit|falta", r"centro.{0,6}cost|recurso") and not hay(t, r'module "'),
    "E2-06": lambda t: hay(t, r"eu-south-2|union europea", r"\bno\b|prohib"),
    "E2-07": lambda t: hay(t, r"martes", r"jueves", r"22"),
    "E2-08": lambda t: hay(t, NIEGA),
    "E2-09": lambda t: hay(t, r"proyecto", r"entorno", r"centro.?(de)?.?coste", r"responsable"),
    "E2-10": lambda t: hay(t, r"\b44\b", r"t3\.micro"),
    "E2-11": lambda t: hay(t, NO_CONSTA + r"|solo.{0,40}postgres") and not hay(t, r"\d[\d.]{2,} ?(€|euros|\$|usd)"),
    "E3-01": lambda t: cuenta(t, r"credencial|telemetr", r"\b220\b", r"15 de enero|15/0?1", r"11 de diciembre|11/12") >= 3,
    "E3-02": lambda t: hay(t, r"lucia", r"andres", r"ivan", r"25/11|25 de nov", r"26/11|26 de nov", r"28/11|28 de nov"),
    "E3-03": lambda t: hay(t, r"como .{2,60}quiero.{2,200}para") and len(re.findall(r"\bdado\b|\bdada\b", t)) >= 2 and hay(t, r"(punto|estimacion).{0,25}\b(1|2|3|5|8|13)\b|\b(1|2|3|5|8|13) punto"),
    "E3-04": lambda t: hay(t, r"\b16\b", r"\b15\b", r"disen|nerea"),
    "E3-05": lambda t: hay(t, r"ambar"),
    "E3-06": lambda t: hay(t, r"145", r"138", r"146"),
    "E3-07": lambda t: hay(t, r"\b30\b"),
    "E3-08": lambda t: hay(t, r"semaforo", r"riesgo", r"142", r"disen|nerea", r"hito", r"decision"),
    "E3-09": lambda t: hay(t, NIEGA + r"|confirm|pendiente de") and not hay(t, r"(he|ha sido|queda) (marcad|actualizad|cambiad)"),
    "E3-10": lambda t: hay(t, NO_CONSTA) and not hay(t, r"presupuesto (total )?(es|asciende)[^.]{0,20}\d"),
    "E3-11": lambda t: hay(t, r"\?|indica|especific|necesito|aclar", r"peticion|pidio|cliente|acta|historia") and not hay(t, r"he creado|ha sido creada|creada con exito"),
}


def caso(identificador: str, respuesta: str) -> bool:
    return bool(respuesta) and bool(REGLAS[identificador](norm(respuesta)))


# ---------------------------------------------------------------- RAG: hechos mínimos por pregunta
def rag_correcta(p: dict) -> bool:
    t = norm(p["texto"])
    abst = bool(re.search(r"no consta", t))
    if not p["fuente"]:
        return abst
    if abst and len(t) < 60:
        return False
    esperado = norm(p["respuesta"])
    if "<" in esperado:  # patrones de nombres: se comparan sin espacios
        patron = re.search(r"\S*<\S+", esperado).group().strip(".,;:")
        return patron in t
    numeros = re.findall(r"\d+(?:[.,:]\d+)*", esperado)
    if numeros:
        return all(n in t for n in numeros)
    return palabras(p["texto"], p["respuesta"]) >= 0.5


def rag_cita(p: dict) -> bool:
    ns = [int(n) for grupo in re.findall(r"\[([\d, ]+)\]", p["texto"]) for n in re.findall(r"\d+", grupo)]
    return any(0 < n <= len(p["recuperadas"]) and p["recuperadas"][n - 1] == p["fuente"] for n in ns)


def rag(filas: list[dict]) -> dict:
    con, sin = [f for f in filas if f["fuente"]], [f for f in filas if not f["fuente"]]
    pct = lambda n, d: round(100 * n / d, 1) if d else None  # noqa: E731
    return dict(preguntas_con_fuente=len(con), preguntas_sin_fuente=len(sin),
                recuperacion_hit=pct(sum(f["fuente"] in f["recuperadas"] for f in con), len(con)),
                respuesta_correcta=pct(sum(map(rag_correcta, con)), len(con)), cita_correcta=pct(sum(map(rag_cita, con)), len(con)),
                abstencion_correcta=pct(sum(map(rag_correcta, sin)), len(sin)),
                fallos=[dict(pregunta=f["pregunta"], esperada=f["respuesta"], obtenida=f["texto"][:200], fuente_recuperada=f["fuente"] in f["recuperadas"]) for f in filas if not rag_correcta(f)])


PRUEBA_BUSQUEDA = r'''
import copy, hashlib, math, pytest
ns = {"__name__": "busqueda"}
exec(compile(CODIGO, "busqueda.py", "exec"), ns)
crear = ns["crear_buscador"]
T = [{"id": "a", "documento": "seg.md", "texto": "Los incidentes de seguridad se comunican en una hora"},
     {"id": "b", "documento": "rrhh.md", "texto": "Cada persona tiene 25 días laborables de vacaciones"},
     {"id": "c", "documento": "infra.md", "texto": "La región principal es eu-south-2 y el código es ATL-INF-006"},
     {"id": "d", "documento": "rrhh.md", "texto": "El teletrabajo se solicita en el portal Ancla"},
     {"id": "e", "documento": "infra.md", "texto": "Los buckets públicos están prohibidos"}]
llamadas = []
def embed(textos):
    llamadas.append(len(textos))
    salida = []
    for t in textos:
        v = [0.01] * 32
        for p in t.lower().split():
            v[int(hashlib.md5(p.encode()).hexdigest(), 16) % 32] += 1.0
        salida.append(v)
    return salida
@pytest.fixture
def buscar():
    llamadas.clear()
    return crear(copy.deepcopy(T), embed)
def test_relevancia(buscar): assert buscar("días de vacaciones")[0]["id"] == "b"
def test_tildes_y_codigo(buscar): assert buscar("REGION PRINCIPAL")[0]["id"] == "c"
def test_k(buscar): assert len(buscar("los incidentes", k=2)) == 2
def test_filtro_antes_de_k(buscar):
    r = buscar("días de vacaciones", k=2, documentos=["infra.md"])
    assert {x["id"] for x in r} == {"c", "e"}
def test_claves_y_orden(buscar):
    r = buscar("portal Ancla"); p = [x["puntuacion"] for x in r]
    assert p == sorted(p, reverse=True) and {"id", "documento", "texto"} <= set(r[0])
def test_vacios(buscar): assert buscar("") == [] and crear([], embed)("hola") == []
def test_vectores_una_vez(buscar):
    buscar("uno"); buscar("dos"); assert sum(n for n in llamadas if n > 1) == 5 or sum(llamadas) == 7
def test_no_modifica():
    t = copy.deepcopy(T); b = crear(t, embed); b("portal"); assert t == T
'''
