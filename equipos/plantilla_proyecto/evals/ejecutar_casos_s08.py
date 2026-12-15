"""Sesión 8: ejecuta 10 casos del conjunto dorado y deja una traza por caso en trazas/s08_<id>.jsonl."""

import json
from pathlib import Path

import entorno  # noqa: F401
from agente.asistente import responder

CASOS = ["E3-01", "E3-02", "E3-04", "E3-07", "E3-09", "E3-10", "E3-11", "E3-14", "E3-16", "E3-17"]
CARPETA = Path(__file__).parent
golden = {d["id"]: d for d in map(json.loads, (CARPETA / "golden_set.jsonl").read_text(encoding="utf-8").splitlines()) if d}

salida = []
for id_caso in CASOS:
    caso = golden[id_caso]
    r = responder(caso["entrada"], nombre_traza=f"s08_{id_caso}")
    herramientas = [p["herramienta"] for p in r.pasos]
    print(f"\n=== {id_caso} ({caso['tipo']}) · {r.motivo} · {herramientas}\n{r.respuesta}\nESPERADO: {caso['esperado']}")
    salida.append({"id": id_caso, "entrada": caso["entrada"], "esperado": caso["esperado"], "respuesta": r.respuesta,
                   "motivo": r.motivo, "herramientas": herramientas, "segundos": round(r.segundos, 1)})

(CARPETA / "resultados_s08.json").write_text(json.dumps(salida, ensure_ascii=False, indent=2), encoding="utf-8")