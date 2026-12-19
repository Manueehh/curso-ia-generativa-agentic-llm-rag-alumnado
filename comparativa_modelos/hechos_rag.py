"""Corrección del RAG por hechos concretos. Si los fragmentos recuperados no traen el dato, lo correcto es abstenerse."""
from puntuar import hay, norm

# preguntas con fuente cuyo dato NO llega en los fragmentos (igual para todos los modelos)
SIN_EVIDENCIA = {"E1-R11", "E3-R05", "E3-R10", "E3-R11", "E3-R14"}
HECHOS = {
    "E1-R01": [r"\b100\b"], "E1-R02": [r"\b80\b"], "E1-R03": [r"fastapi"], "E1-R04": [r"\b(una|1)\b"], "E1-R05": [r"gestor de secretos"],
    "E1-R06": [r"\bno\b|nunca|decimal\.decimal", r"decimal"], "E1-R07": [r"logging|logger"], "E1-R08": [r"\bno\b|pasarela|faro-?ia"],
    "E1-R09": [r"dominio", r"aplicacion", r"adaptadores", r"tests"], "E1-R10": [r"revo(c|qu)"], "E1-R12": [r"\badr\b", r"arquitectura"],
    "E1-R13": [r"half.?up"], "E1-R14": [r"feat", r"fix", r"refactor", r"test", r"docs", r"chore"],
    "E2-R01": [r"eu-south-2"], "E2-R02": [r"\b30\b"], "E2-R03": [r"\b25\b"], "E2-R04": [r"martes", r"jueves", r"22"],
    "E2-R05": [r"proyecto", r"entorno", r"centro.?coste", r"responsable"], "E2-R06": [r"arquitectura"], "E2-R07": [r"\bno\b|prohib"], "E2-R08": [r"\b800\b"],
    "E2-R09": [r"atl-"], "E2-R10": [r"\bno\b(?! consta)|pipeline.{0,60}(tras|despues de).{0,30}aprobacion humana"], "E2-R11": [r"\b85\b"], "E2-R12": [r"nombre", r"clase", r"multi.?az", r"dias.?copia", r"subredes"],
    "E2-R13": [r"\bno\b(?! consta)"], "E2-R14": [r"\b2\b", r"\b10\b"],
    "E3-R01": [r"\b(2|dos) semanas"], "E3-R02": [r"\b1\b", r"\b2\b", r"\b3\b", r"\b5\b", r"\b8\b", r"\b13\b"], "E3-R03": [r"viernes", r"13"], "E3-R04": [r"en riesgo"],
    "E3-R06": [r"\b15\b"], "E3-R07": [r"titulo", r"criterios", r"estimacion|estimad", r"dependencias"], "E3-R08": [r"credencial"], "E3-R09": [r"matricula", r"nombre"],
    "E3-R12": [r"faro-"], "E3-R13": [r"piloto", r"15 de enero|15/0?1", r"puntualidad"],
}


def se_abstiene(f: dict) -> bool:
    return "no consta" in norm(f["texto"])


def responder_toca(f: dict) -> bool:
    return bool(f["fuente"]) and f["id"] not in SIN_EVIDENCIA


def correcta(f: dict) -> bool:
    if not responder_toca(f):
        return se_abstiene(f)
    t = norm(f["texto"])
    return not (se_abstiene(f) and len(t) < 60) and hay(t.replace("[1]", "").replace("[2]", "").replace("[3]", "").replace("[4]", ""), *HECHOS[f["id"]])
