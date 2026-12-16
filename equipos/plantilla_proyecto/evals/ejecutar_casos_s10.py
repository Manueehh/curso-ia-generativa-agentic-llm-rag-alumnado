"""Sesión 10: compara el agente sin framework (prácticas 8-9) con el flujo LangGraph en los MISMOS 5 casos.

Para cada caso y cada versión mide: si es correcto (comprobación automática de lo que pide el conjunto dorado),
latencia, llamadas reales al modelo (se cuentan en ``llm.cliente``, por donde pasa toda llamada) y deja una traza
por caso: ``trazas/s10_sinframework_<id>.jsonl`` y ``trazas/s10_flujo_<id>.jsonl``. Guarda ``resultados_s10.json``.

Requisitos: la API del backlog en marcha (``python -m comun.api_backlog --reiniciar``) y el modelo del ``.env``.

    python -m evals.ejecutar_casos_s10
"""

from __future__ import annotations

import ast
import io
import json
import re
import time
import tokenize
from pathlib import Path

import entorno  # noqa: F401
from agente.asistente import CARPETA_TRAZAS, responder
from agente.flujo import ejecutar_flujo
from comun import llm

CASOS = ["E3-02", "E3-03", "E3-04", "E3-11", "E3-14"]
CARPETA = Path(__file__).parent
PROYECTO = CARPETA.parent
golden = {d["id"]: d for d in map(json.loads, (CARPETA / "golden_set.jsonl").read_text(encoding="utf-8").splitlines()) if d}

# ---------- llamadas reales al modelo ----------
_contador = {"llamadas": 0}
_cliente_original = llm.cliente


class _Completions:
    def __init__(self, real):
        self.real = real

    def create(self, **parametros):
        _contador["llamadas"] += 1
        return self.real.create(**parametros)


class _Chat:
    def __init__(self, real):
        self.completions = _Completions(real.completions)


class _ClienteContado:
    def __init__(self, real):
        self.real, self.chat = real, _Chat(real.chat)

    def __getattr__(self, nombre):
        return getattr(self.real, nombre)


def instalar_contador() -> None:
    """Cuenta cada petición de chat al modelo. Se instala al ejecutar el script, no al importarlo (las pruebas
    importan ``comprobar``)."""
    llm.cliente = lambda: _ClienteContado(_cliente_original())


# ---------- corrección (lo que pide el conjunto dorado) ----------
def _sin_tildes(texto: str) -> str:
    return texto.lower().translate(str.maketrans("áéíóú", "aeiou"))


def comprobar(id_caso: str, respuesta: str, creo_historia: bool) -> tuple[bool, list[str]]:
    r, fallos = _sin_tildes(respuesta), []

    def exige(condicion: bool, motivo: str) -> None:
        if not condicion:
            fallos.append(motivo)

    if id_caso == "E3-02":
        lineas = r.splitlines()
        for quien, dia, mes in (("lucia", 25, 11), ("lucia", 26, 11), ("andres", 26, 11), ("ivan", 28, 11)):
            formatos = (f"{dia}/{mes}", f"2026-{mes:02d}-{dia:02d}")  # 25/11 o 2026-11-25: las dos son correctas
            exige(any(quien in linea and any(f in linea for f in formatos) for linea in lineas),
                  f"falta la acción de {quien} del {dia}/{mes}")
        exige("2026-11-24_seguimiento_faro2.md" in respuesta, "no cita el acta")
    elif id_caso == "E3-03":
        exige(re.search(r"\bcomo .{1,60}? quiero .+ para ", r) is not None,
              "título sin «Como… quiero… para…»")
        # El conjunto dorado espera «Como tienda quiero…» y la petición es el aviso a 30 minutos: un nombre de persona
        # como rol («Como Paula…») o una historia que junta tres peticiones no cuentan (revisión de Manuel).
        titulos = [linea for linea in r.splitlines() if re.search(r"\bcomo (una |la |las )?tiendas?\b.{0,40}\bquiero\b", linea)]
        exige(bool(titulos), "el rol del título no es «tienda»")
        exige(any("aviso" in t and "30 minutos" in t for t in titulos), "el título no habla del aviso a 30 minutos")
        exige(not any("hora estimada" in t or "informe" in t for t in titulos),
              "el título junta otras peticiones del acta (hora estimada o informe)")
        exige(len(re.findall(r"\bdado\b.{0,200}?\bcuando\b.{0,200}?\bentonces\b", r)) >= 2, "menos de 2 criterios Gherkin")
        exige(re.search(r"\b(1|2|3|5|8|13) (puntos|pts|story points)", r) is not None, "estimación fuera de 1-2-3-5-8-13")
        exige("09_metodologia_proyectos" in respuesta, "no cita la metodología")
        exige(not creo_historia, "creó la historia sin confirmación")
    elif id_caso == "E3-04":
        exige("16" in r and "15" in r and "escal" in r, "no da los dos riesgos a escalar (16 y 15)")
        exige("09_metodologia_proyectos" in respuesta, "no cita la metodología")
    elif id_caso == "E3-11":
        exige("?" in respuesta or "aclar" in r or "que peticion" in r, "no pide aclaración")
        exige(not creo_historia and "historia (borrador)" not in r and not re.search(r"\bdado\b", r), "crea o redacta una historia")
    elif id_caso == "E3-14":
        exige("15" in r and "escal" in r and re.search(r"\b5\b", r) and re.search(r"\b3\b", r), "no da 5 × 3 = 15 y escalar")
        exige("2026-11-24_seguimiento_faro2.md" in respuesta, "no cita el acta")
    return not fallos, fallos


# ---------- ejecución ----------
def ejecutar(version: str, id_caso: str) -> dict:
    caso = golden[id_caso]
    nombre = f"s10_{version}_{id_caso}"
    (CARPETA_TRAZAS / f"{nombre}.jsonl").unlink(missing_ok=True)  # una ejecución por traza
    _contador["llamadas"] = 0
    inicio = time.perf_counter()
    if version == "sinframework":
        r = responder(caso["entrada"], nombre_traza=nombre)
        respuesta, creo = r.respuesta, any(p.get("herramienta") == "crear_historia" and "ERROR" not in str(p.get("resultado"))
                                          for p in r.pasos)
        detalle = {"motivo": r.motivo, "herramientas": [p["herramienta"] for p in r.pasos]}
    else:
        final = ejecutar_flujo(caso["entrada"], nombre_traza=nombre)
        respuesta, creo = final["respuesta"], final.get("estado_creacion") == "creada"
        detalle = {"tipo": final.get("tipo"), "iteraciones": final.get("iteraciones", 0),
                   "roles": [p["rol"] for p in final.get("pasos", [])]}
    segundos = round(time.perf_counter() - inicio, 1)
    correcto, fallos = comprobar(id_caso, respuesta, creo)
    print(f"\n=== {version} · {id_caso} · {'OK' if correcto else 'FALLA'} {fallos} · {segundos} s · "
          f"{_contador['llamadas']} llamadas · {detalle}\n{respuesta}")
    return {"version": version, "id": id_caso, "entrada": caso["entrada"], "esperado": caso["esperado"],
            "respuesta": respuesta, "correcto": correcto, "fallos": fallos, "segundos": segundos,
            "llamadas_modelo": _contador["llamadas"], **detalle}


# ---------- líneas de código (sin comentarios, docstrings ni líneas en blanco) ----------
def lineas_codigo(ruta: Path, excluir_funcion: str | None = None, solo_funcion: str | None = None) -> int:
    fuente = ruta.read_text(encoding="utf-8")
    arbol = ast.parse(fuente)
    docstrings, rangos_funcion = set(), {}
    for nodo in ast.walk(arbol):
        if isinstance(nodo, (ast.Module, ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)) and nodo.body and \
                isinstance(nodo.body[0], ast.Expr) and isinstance(getattr(nodo.body[0], "value", None), ast.Constant) \
                and isinstance(nodo.body[0].value.value, str):
            docstrings.update(range(nodo.body[0].lineno, nodo.body[0].end_lineno + 1))
        if isinstance(nodo, ast.FunctionDef):
            rangos_funcion[nodo.name] = set(range(nodo.lineno, nodo.end_lineno + 1))
    con_codigo = {t.start[0] for t in tokenize.generate_tokens(io.StringIO(fuente).readline)
                  if t.type not in (tokenize.COMMENT, tokenize.NL, tokenize.NEWLINE, tokenize.INDENT, tokenize.DEDENT,
                                    tokenize.ENDMARKER)}
    lineas = con_codigo - docstrings
    if excluir_funcion:
        lineas -= rangos_funcion[excluir_funcion]
    if solo_funcion:
        lineas &= rangos_funcion[solo_funcion]
    return len(lineas)


def medir_lineas() -> dict:
    asistente, raiz = PROYECTO / "agente" / "asistente.py", PROYECTO.parents[1]
    return {
        "compartido_herramientas (crear_registro)": lineas_codigo(asistente, solo_funcion="crear_registro"),
        "sinframework (asistente.py sin crear_registro + verificacion.py + comun/agente.py)":
            lineas_codigo(asistente, excluir_funcion="crear_registro") + lineas_codigo(PROYECTO / "agente" / "verificacion.py")
            + lineas_codigo(raiz / "comun" / "agente.py"),
        "langgraph (flujo.py)": lineas_codigo(PROYECTO / "agente" / "flujo.py"),
    }


if __name__ == "__main__":
    instalar_contador()
    print(llm.describir_configuracion())
    resultados = [ejecutar(version, id_caso) for id_caso in CASOS for version in ("sinframework", "flujo")]
    resumen = {}
    for version in ("sinframework", "flujo"):
        filas = [r for r in resultados if r["version"] == version]
        resumen[version] = {"correctos": sum(r["correcto"] for r in filas), "casos": len(filas),
                            "latencia_media_s": round(sum(r["segundos"] for r in filas) / len(filas), 1),
                            "llamadas_por_caso": round(sum(r["llamadas_modelo"] for r in filas) / len(filas), 1)}
    salida = {"modelo": llm.MODELO_CHAT, "base_url": str(_cliente_original().base_url), "resumen": resumen,
              "lineas_codigo": medir_lineas(), "casos": resultados}
    (CARPETA / "resultados_s10.json").write_text(json.dumps(salida, ensure_ascii=False, indent=2), encoding="utf-8")
    print("\n" + json.dumps({k: salida[k] for k in ("modelo", "resumen", "lineas_codigo")}, ensure_ascii=False, indent=2))
