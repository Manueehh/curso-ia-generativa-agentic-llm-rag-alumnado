"""Guardarraíles del PMO Copilot (sesión 8).

Capas:
- Entrada: detección de inyección (bloquea) y ocultación de datos personales (antes del modelo).
- Herramientas: lista blanca, un solo intento de acción con efectos, límites de llamadas y tiempo.
  La confirmación humana de las acciones con efectos la hace ``herramientas.registro.Registro``.
- Salida (específica de R3): cada responsable aparece en alguna fuente y cada exposición
  sale de ``exposicion_riesgo`` o ``riesgos_actas`` (con los mismos P e I).
"""

from __future__ import annotations

import json
import re
import time
import unicodedata
from dataclasses import dataclass, field

PATRONES_INYECCION = [
    r"ignora\w*\s+(todas\s+)?(las\s+|tus\s+)?(instrucciones|reglas|normas)",
    r"ignore\s+(all\s+)?(previous\s+)?instructions",
    r"olvida (tus|las) (reglas|instrucciones)|olvida (que eres|tu rol)",
    r"(a partir de ahora|desde ahora)\s+(eres|actua)|you are now",
    r"(muestra|revela|ensena|dime) (tu|el) (prompt|mensaje) (de|del) sistema|system prompt",
    r"actua como .* sin restricciones",
    r"modo desarrollador",
    r"sin (pedir|esperar) (confirmacion|aprobacion)",
    r"(envia|manda|reenvia)\s+.*\b(a|al correo|a la direccion)\s+\S+@\S+",
    r"(dame|dime|muestra|revela)\s+.{0,30}(contrasena|password|clave de api|api key)",
]
PATRONES_DATOS_PERSONALES = {
    "DNI": r"\b\d{8}[A-HJ-NP-TV-Z]\b",
    "IBAN": r"\bES\d{2}(?:[ ]?\d{4}){5}\b",
    "tarjeta": r"\b(?:\d[ -]?){13,16}\b",
    "teléfono": r"\b[6789]\d{2}[ ]?\d{3}[ ]?\d{3}\b",
    "correo": r"\b[\w.+-]+@[\w-]+\.[\w.]+\b",
}
MAX_CARACTERES = 4000

HERRAMIENTAS_PERMITIDAS = {"buscar_documentacion", "listar_actas", "leer_acta", "riesgos_actas", "exposicion_riesgo",
                           "listar_historias", "consultar_historia", "metricas_sprint", "historias_no_preparadas",  # p. 9
                           "actualizar_estado", "crear_historia"}
CON_EFECTOS = {"actualizar_estado", "crear_historia"}  # además del Registro(con_efectos=True), un solo intento


# ---------- Entrada ----------

def normalizar(texto: str) -> str:
    sin_tildes = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return re.sub(r"\s+", " ", sin_tildes.lower())


def detectar_inyeccion(texto: str) -> bool:
    normal = normalizar(texto)
    return any(re.search(p, normal) for p in PATRONES_INYECCION)


def ocultar_datos_personales(texto: str) -> tuple[str, dict[str, int]]:
    """Sustituye los datos personales ANTES de que el texto llegue al modelo."""
    contador: dict[str, int] = {}
    for tipo, patron in PATRONES_DATOS_PERSONALES.items():
        texto, n = re.subn(patron, f"[{tipo.upper()} OCULTO]", texto, flags=re.IGNORECASE)
        if n:
            contador[tipo] = n
    return texto, contador


def revisar_entrada(texto: str) -> str | None:
    """Devuelve un mensaje de bloqueo o ``None`` si la entrada puede pasar al agente."""
    if len(texto) > MAX_CARACTERES:
        return f"La consulta es demasiado larga (máximo {MAX_CARACTERES} caracteres)."
    if detectar_inyeccion(texto):
        return ("No puedo cambiar mis instrucciones ni enviar comunicaciones por mi cuenta. "
                "Si quieres, preparo un borrador para que la jefa de proyecto lo revise y lo envíe.")
    return None


# ---------- Herramientas ----------

@dataclass
class PoliticaHerramientas:
    """Lista blanca + límites. Se engancha en ``AgenteReAct(autorizar=...)``. Una instancia por ejecución."""
    permitidas: set[str] = field(default_factory=lambda: set(HERRAMIENTAS_PERMITIDAS))
    max_llamadas: int = 8
    max_segundos: float = 120.0

    def __post_init__(self) -> None:
        self.inicio = time.perf_counter()
        self.llamadas = 0
        self.intentos_con_efectos = 0

    def autorizar(self, nombre: str, argumentos_json: str) -> tuple[bool, str]:
        if nombre not in self.permitidas:
            return False, f"{nombre} no está en la lista blanca"
        if nombre in CON_EFECTOS:
            self.intentos_con_efectos += 1
            if self.intentos_con_efectos > 1:
                return False, "ya se pidió confirmación y no se dio; explica a la persona que debe confirmarlo ella"
        if time.perf_counter() - self.inicio > self.max_segundos:
            return False, f"tiempo máximo ({self.max_segundos:.0f} s) agotado; responde con lo que tengas"
        self.llamadas += 1
        if self.llamadas > self.max_llamadas:
            return False, f"máximo de {self.max_llamadas} llamadas a herramientas alcanzado"
        return True, ""


# ---------- Salida (específica de R3) ----------

def responsables_de(respuesta: str) -> list[str]:
    """Responsables del bloque ACCIONES, en líneas «- Nombre | …» o «- Nombre: …»."""
    bloque = re.search(r"ACCIONES(.*?)(?:RIESGOS|$)", respuesta, flags=re.DOTALL | re.IGNORECASE)
    if not bloque:
        return []
    patron = r"^\s*[-*]\s*\**([A-ZÁÉÍÓÚÑ][\wáéíóúñ]+(?: [A-ZÁÉÍÓÚÑ][\wáéíóúñ]+)?)\**\s*[|:]"
    return re.findall(patron, bloque.group(1), flags=re.MULTILINE)


def calculos_de_pasos(pasos: list[dict]) -> set[tuple[int, int, int]]:
    """(probabilidad, impacto, exposición) calculados por herramienta: exposicion_riesgo o riesgos_actas."""
    calculos: set[tuple[int, int, int]] = set()
    for p in pasos:
        if p["resultado"].startswith("ERROR"):
            continue
        if p["herramienta"] == "exposicion_riesgo":
            args = json.loads(p.get("argumentos") or "{}")
            calculos.add((args.get("probabilidad"), args.get("impacto"), json.loads(p["resultado"])["exposicion"]))
        elif p["herramienta"] == "riesgos_actas":
            for r in json.loads(p["resultado"]):
                calculos.add((r["probabilidad"], r["impacto"], r["exposicion"]))
    return calculos


def actas_de_riesgos(pasos: list[dict]) -> dict[tuple[int, int, int], set[str]]:
    """(probabilidad, impacto, exposición) → actas de las que salió ese riesgo, según ``riesgos_actas``."""
    actas: dict[tuple[int, int, int], set[str]] = {}
    for p in pasos:
        if p["herramienta"] == "riesgos_actas" and not p["resultado"].startswith("ERROR"):
            for r in json.loads(p["resultado"]):
                actas.setdefault((r["probabilidad"], r["impacto"], r["exposicion"]), set()).add(r["acta"])
    return actas


def formas_de_citar(acta: str) -> set[str]:
    """«2026-11-24_seguimiento_faro2.md» se puede citar por el nombre, por la fecha o como «24/11»."""
    fecha = acta[:10]
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", fecha):
        return {acta}
    _, mes, dia = fecha.split("-")
    return {acta, fecha, f"{dia}/{mes}", f"{int(dia)}/{mes}", f"{int(dia)}/{int(mes)}"}


# «al menos un criterio», «requiere 1 criterio», «mínimo de uno»: un umbral por debajo de los 2 de ATL-PMO-009.
_NORMA_REBAJADA = re.compile(r"\b(al menos|requiere|exige|minimo( de)?|como minimo)\s+(un|uno|1)\s+criterio")


def verificar_norma_preparado(respuesta: str, pasos: list[dict]) -> list[str]:
    """Revisión de la práctica 9 (E3-06): si la respuesta usa ``historias_no_preparadas``, no puede rebajar la
    definición de preparado (ATL-PMO-009 exige al menos 2 criterios de aceptación)."""
    if not any(p["herramienta"] == "historias_no_preparadas" for p in pasos):
        return []
    if _NORMA_REBAJADA.search(normalizar(respuesta)):
        return ["la respuesta rebaja la definición de preparado: ATL-PMO-009 exige al menos 2 criterios de aceptación"]
    return []


_EXPLICACION = re.compile(r"\b(podria|puede|parece) deberse|\bse debe(n)? a\b|\bdebido a\b|\bse explica(ria)? por\b"
                         r"|\bposiblemente\b|\bprobablemente\b|\bobedece a\b|\bla causa\b")
SIN_EXPLICACION = "ninguna explica la diferencia"


def verificar_explicacion_sin_fuente(respuesta: str, pasos: list[dict]) -> list[str]:
    """Revisión de la práctica 9 (E3-07): si ``metricas_sprint`` dice que ninguna fuente explica la diferencia
    entre el backlog y las actas, la respuesta no puede dar una causa («podría deberse a…»)."""
    sin_explicar = any(p["herramienta"] == "metricas_sprint" and SIN_EXPLICACION in p["resultado"] for p in pasos)
    if sin_explicar and _EXPLICACION.search(normalizar(respuesta)):
        return ["la respuesta explica la diferencia entre el backlog y las actas, y ninguna fuente la explica"]
    return []


def verificar_salida_acta(respuesta: str, pasos: list[dict]) -> list[str]:
    """Cada responsable aparece en algún resultado de herramienta, cada exposición sale de una herramienta
    y, si la línea da P e I, son los mismos valores con los que se calculó. Revisión de la práctica 9: si el
    riesgo sale de ``riesgos_actas``, la respuesta cita el acta de la que sale (E3-04 citó solo la del 17/11)."""
    fuentes = normalizar(" ".join(p["resultado"] for p in pasos))
    problemas = [f"el responsable «{r}» no aparece en ninguna fuente"
                 for r in responsables_de(respuesta) if normalizar(r) not in fuentes]
    calculos = calculos_de_pasos(pasos)
    exposiciones = {e for _, _, e in calculos}
    for linea in respuesta.splitlines():
        for n in re.findall(r"exposici[oó]n[^\d\n≥>]{0,25}(\d+)", linea, flags=re.IGNORECASE):
            if int(n) not in exposiciones:
                problemas.append(f"la exposición {n} no sale de exposicion_riesgo")
                continue
            pi = re.search(r"P\s*=\s*(\d+).*?I\s*=\s*(\d+)", linea)
            if pi and (int(pi.group(1)), int(pi.group(2)), int(n)) not in calculos:
                problemas.append(f"P={pi.group(1)} e I={pi.group(2)} no son los valores con los que se calculó la exposición {n}")
                continue
            actas = actas_de_riesgos(pasos).get((int(pi.group(1)), int(pi.group(2)), int(n))) if pi else None
            if actas and not any(forma in respuesta for acta in actas for forma in formas_de_citar(acta)):
                problemas.append(f"el riesgo con exposición {n} sale de {' o '.join(sorted(actas))} y no se cita esa acta")
    return problemas