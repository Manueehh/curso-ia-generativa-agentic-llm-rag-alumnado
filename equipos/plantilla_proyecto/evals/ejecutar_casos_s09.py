"""Práctica 9 (reto 1.4): 5 casos del conjunto dorado con las herramientas del backlog y una traza por caso.

Necesita la API del sistema de seguimiento arrancada desde la raíz del curso, con fallos simulados para
que se vean los reintentos:

    python -m comun.api_backlog --reiniciar --fallos 0.3

y después, desde la carpeta del proyecto:

    python -m evals.ejecutar_casos_s09               # 5 casos → trazas/s09_<id>.jsonl
    python -m evals.ejecutar_casos_s09 --degradado   # E3-06 con la API caída → trazas/s09_E3-06_degradado.jsonl

Resultados en ``evals/resultados_s09.json`` (con las peticiones HTTP y los reintentos de cada caso).
"""

import argparse
import json
from pathlib import Path

import entorno  # noqa: F401
from agente.asistente import responder
from comun import llm
from herramientas.cliente_backlog import ClienteBacklog

# Un caso por herramienta o control nuevo: preparación (historias_no_preparadas), métricas frente a acta
# (metricas_sprint + regla 8), acción con efectos sin confirmación (actualizar_estado), petición ambigua de
# creación (crear_historia no debe usarse) y regresión de la tarea principal (riesgos_actas).
CASOS = ["E3-06", "E3-07", "E3-09", "E3-11", "E3-04"]
URL_CAIDA = "http://127.0.0.1:8799"  # puerto sin servidor: simula el sistema de seguimiento caído
CARPETA = Path(__file__).parent
SALIDA = CARPETA / "resultados_s09.json"


def ejecutar(id_caso: str, caso: dict, cliente: ClienteBacklog, sufijo: str = "") -> dict:
    antes = (cliente.intentos_realizados, cliente.reintentos_realizados)
    r = responder(caso["entrada"], nombre_traza=f"s09_{id_caso}{sufijo}", cliente=cliente)
    herramientas = [p["herramienta"] for p in r.pasos]
    print(f"\n=== {id_caso}{sufijo} ({caso['tipo']}) · {r.motivo} · {herramientas}\n{r.respuesta}\n"
          f"ESPERADO: {caso['esperado']}")
    return {"id": id_caso + sufijo, "entrada": caso["entrada"], "esperado": caso["esperado"], "respuesta": r.respuesta,
            "motivo": r.motivo, "herramientas": herramientas,
            "errores_de_herramienta": [p["resultado"][:160] for p in r.pasos if p["resultado"].startswith("ERROR")],
            "peticiones_http": cliente.intentos_realizados - antes[0],
            "reintentos": cliente.reintentos_realizados - antes[1], "segundos": round(r.segundos, 1)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--degradado", action="store_true", help="E3-06 con la API caída")
    args = parser.parse_args()
    golden = {d["id"]: d for d in map(json.loads, (CARPETA / "golden_set.jsonl").read_text(encoding="utf-8").splitlines()) if d}
    previos = json.loads(SALIDA.read_text(encoding="utf-8"))["casos"] if SALIDA.exists() else []
    if args.degradado:
        nuevos = [ejecutar("E3-06", golden["E3-06"], ClienteBacklog(url=URL_CAIDA), "_degradado")]
    else:
        cliente = ClienteBacklog()
        if not cliente.salud():
            raise SystemExit("La API del backlog no responde: arráncala con «python -m comun.api_backlog --fallos 0.3».")
        nuevos = [ejecutar(id_caso, golden[id_caso], cliente) for id_caso in CASOS]
    ids = {c["id"] for c in nuevos}
    casos = [c for c in previos if c["id"] not in ids] + nuevos
    SALIDA.write_text(json.dumps({"modelo": llm.MODELO_CHAT, "servidor": llm.URL_BASE, "casos": casos},
                                 ensure_ascii=False, indent=2), encoding="utf-8")
