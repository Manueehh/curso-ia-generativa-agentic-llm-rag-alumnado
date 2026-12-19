"""Ejecuta los pipelines documentales de la práctica 12 con el modelo real y guarda salidas y resultados.

    python -m soluciones_profesor.sesion_12.practica.ejecutar [e1_devassist e2_infrapilot e3_pmo_copilot]
"""

from __future__ import annotations

import importlib
import json
import sys
import time
from pathlib import Path

from comun import llm

from .nucleo import BASE_PRACTICA, muestra_revision

EQUIPOS = ("e1_devassist", "e2_infrapilot", "e3_pmo_copilot")


def ejecutar_equipo(equipo: str) -> dict:
    modulo = importlib.import_module(f".{equipo}.documental.pipeline", __package__)
    inicio = time.perf_counter()
    resultados = modulo.ejecutar_lote(con_juez=True)
    segundos = round(time.perf_counter() - inicio, 1)
    ids = [r["doc_id"] for r in resultados]
    muestra = muestra_revision(ids, porcentaje=20, semilla=42, minimo=1)
    resumen = {
        "equipo": equipo,
        "modelo_redaccion": llm.MODELO_CHAT,
        "modelo_juez": llm.MODELO_CHAT,
        "huella_prompt": modulo.HUELLA_PROMPT,
        "huella_rubrica": modulo.HUELLA_RUBRICA,
        "normativa": modulo.NORMATIVA,
        "segundos_total": segundos,
        "muestra_revision_20pct": muestra,
        "documentos": resultados,
    }
    destino = Path(BASE_PRACTICA) / equipo / "salidas" / "validacion.json"
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(json.dumps(resumen, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    return resumen


def main(argv: list[str] | None = None) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    objetivos = argv if argv is not None else sys.argv[1:]
    seleccion = objetivos or list(EQUIPOS)
    for equipo in seleccion:
        print(f"\n=== {equipo} ({llm.MODELO_CHAT}) ===", flush=True)
        res = ejecutar_equipo(equipo)
        for doc in res["documentos"]:
            det_ok = sum(1 for c in doc["comprobaciones"] if c["ok"])
            det_tot = len(doc["comprobaciones"])
            j = doc["juicio"]
            nota = f"{j['total']}/8 (cumple={j['cumple']})" if j else "sin juez"
            fallos = [c["comprobacion"] for c in doc["comprobaciones"] if not c["ok"]]
            print(f"  - {doc['doc_id']}: det {det_ok}/{det_tot} {fallos or ''} | juez {nota} | {doc['veredicto']}", flush=True)
        print(f"  Tiempo total {equipo}: {res['segundos_total']} s | muestra 20 %: {res['muestra_revision_20pct']}", flush=True)


if __name__ == "__main__":
    main()
