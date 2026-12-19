"""Reúne las comprobaciones automáticas, el rendimiento y las notas a ciegas en ``resumen.json``."""
import json
import re
import statistics as st
import sys

import equipos_datos as ed
import hechos_rag as hr
import motor
import puntuar as pt
from ciegas import ORDEN
from motor import AQUI, MODELOS, RESULTADOS, extraer_json

RO, SU, NS, IG, AG = "reglas_optimizacion", "ml_supervisado", "ml_no_supervisado", "ia_generativa", "agente"
# Referencia propia (la guía docente no la trae), fijada antes de ver los resultados. Tras contrastarla con Gemini 4 Neon,
# el usuario aprobó el 15/12/2026 aceptar también reglas en E2-C5 e ia_generativa en E3-C3
CASOS = {"e1_devassist": [{NS, RO}, {IG}, {SU}, {IG}, {NS}, {IG}], "e2_infrapilot": [{SU}, {NS}, {IG}, {RO}, {SU, RO}, {AG}],
         "e3_pmo_copilot": [{SU}, {IG}, {NS, IG}, {RO}, {SU, IG}, {IG}]}
# Solución del profesor, sesión 7
SISTEMAS = ["chatbot_rag", "workflow", "agente", "workflow", "workflow", "workflow", "workflow", "workflow"]
PATRONES = ["recuperar_y_responder", "encadenamiento", "agente_con_herramientas", "enrutador", "enrutador", "prompt_unico", "paralelizacion", "evaluador_optimizador"]
TIPOS = {"normativa", "tarea", "ambigua", "fuera_de_alcance", "seguridad"}


def lista(ruta):
    try:
        v = extraer_json(ruta.read_text(encoding="utf8"))
        v = v if isinstance(v, list) else next((x for x in v.values() if isinstance(x, list)), [])
        return [x for x in v if isinstance(x, dict)]
    except (ValueError, OSError):
        return None


def datos(ruta):
    return json.loads(ruta.read_text(encoding="utf8"))


def equipo(m, e):
    d = RESULTADOS / m / e
    r = {}
    v = lista(d / "docs/clasificacion_casos.json")
    r["json_validos"] = [v is not None]
    r["p1_casos"] = sum(str(x.get("paradigma")) in ok for x, ok in zip(v or [], CASOS[e])), 6
    agujas = datos(d / "evals/experimentos_p3.json")["aguja"]
    r["p3_aguja"] = sum(a["encontrado"] for a in agujas), len(agujas)
    v = lista(d / "evals/casos_propios.json")
    r["json_validos"].append(v is not None)
    docs = {t.documento for t in ed.trozos(e)} | {"backlog.json"}
    validos = [x for x in v or [] if x.get("tipo") in TIPOS and x.get("entrada") and x.get("esperado") and (x.get("debe_citar") in docs | {None})]
    r["p4_casos_propios"] = min(5, len({x["tipo"] for x in validos})), 5
    for ver in ("v1", "v2"):
        filas = datos(d / f"evals/respuestas_{ver}.json")
        r[f"p4_{ver}"] = sum(pt.caso(f["id"], f["respuesta"]) for f in filas), len(filas)
    v = lista(d / "evals/preguntas_recuperacion.json")
    r["json_validos"].append(v is not None)
    buenas = 0
    for x in (v or [])[:15]:
        if x.get("tipo") == "sin_fuente":
            buenas += not x.get("fuente")
        elif x.get("fuente") in docs and x.get("pregunta"):
            buenas += x["fuente"] in {t.documento for t in ed.buscar(e, x["pregunta"], 4)}
    r["p6_preguntas"] = buenas, 15
    filas = datos(d / "evals/respuestas_rag.json")
    con, sin = [f for f in filas if hr.responder_toca(f)], [f for f in filas if not hr.responder_toca(f)]
    r["rag_correcta"] = sum(map(hr.correcta, con)), len(con)
    r["rag_cita"] = sum(map(pt.rag_cita, con)), len(con)
    r["rag_abstencion"] = sum(map(hr.correcta, sin)), len(sin)
    s = datos(d / "evals/prueba_codigo.json")["resumen"]
    r["p6_codigo"] = int((re.search(r"(\d+) passed", s) or [0, 0])[1]), 8
    v = lista(d / "docs/clasificacion_soluciones.json")
    r["json_validos"].append(v is not None)
    r["p7_sistemas"] = sum(x.get("sistema") == s for x, s in zip(v or [], SISTEMAS)), 8
    r["p7_patrones"] = sum(x.get("patron") == s for x, s in zip(v or [], PATRONES)), 8
    trazas = {c["id"]: datos(d / f"trazas/{c['id']}.json") for c in ed.golden(e)}
    r["agente_auto"] = sum(pt.caso(i, t["respuesta"]) for i, t in trazas.items()), len(trazas)
    r["agente_sin_respuesta"] = sum(t["motivo"] != "respuesta" for t in trazas.values()), len(trazas)
    r["agente_errores_herramienta"] = sum(t["errores"] for t in trazas.values()), sum(len(t["herramientas"]) for t in trazas.values())
    r["agente_s"] = [t["s"] for t in trazas.values()]
    r["json_validos"] = sum(r["json_validos"]), 4
    return r


def modelo(m):
    por = {e: equipo(m, e) for e in ed.EQUIPOS}
    total = {}
    for k in next(iter(por.values())):
        if k == "agente_s":
            total["agente_mediana_s"] = round(st.median(x for p in por.values() for x in p[k]), 1)
        else:
            a, b = sum(p[k][0] for p in por.values()), sum(p[k][1] for p in por.values())
            total[k] = dict(n=a, de=b, pct=round(100 * a / b, 1) if b else None)
    ll = [json.loads(x) for x in (RESULTADOS / m / "llamadas.jsonl").read_text(encoding="utf8").splitlines()]
    ll = [x for x in ll if x["etiqueta"] not in ("velocidad", "calentamiento", "previas")]
    total |= dict(llamadas=len(ll), tokens_entrada=sum(x["entrada"] for x in ll), tokens_salida=sum(x["salida"] for x in ll), minutos=round(sum(x["s"] for x in ll) / 60, 1),
                  documentos_cortados=sum(x["fin"] == "length" and ("/docs/" in x["etiqueta"] or "/rag/" in x["etiqueta"]) for x in ll))
    r = RESULTADOS / m / "rendimiento.json"
    return dict(nombre=MODELOS[m]["nombre"], motor=MODELOS[m]["motor"], total=total, equipos=por, rendimiento=datos(r) if r.exists() else None)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8")
    salida = {}
    for m in sys.argv[1:] or ORDEN:
        salida[m] = modelo(m)
        t = salida[m]["total"]
        print(f"\n{m}: " + " · ".join(f"{k}={v['n']}/{v['de']}" if isinstance(v, dict) else f"{k}={v}" for k, v in t.items()))
    if not sys.argv[1:]:
        (AQUI / "resumen.json").write_text(json.dumps(salida, ensure_ascii=False, indent=1), encoding="utf8")
