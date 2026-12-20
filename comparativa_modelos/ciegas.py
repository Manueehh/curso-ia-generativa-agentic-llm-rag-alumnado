"""Corrección a ciegas: mezcla las entregas bajo códigos y guarda la clave aparte.

    python ciegas.py preparar   -> correccion/agente.md, correccion/docs_<practica>.md y correccion/_clave.json
"""
import json
import random
import re
import sys

import equipos_datos as ed
from motor import AQUI, MODELOS, RESULTADOS

DEST = AQUI / "correccion"
ORDEN = ["gpt-6.2-sol", "qwen36-35b", "inkling2-mini", "qwen3-coder-30b", "qwen38-flash-next-iq2xs", "gemma4-12b", "qwen3-8b", "granite4-micro"]
# un equipo por documento, rotando, para que los tres pesen parecido
DOCS = {"p1_mapa": ("docs/mapa_conceptual.md", "e1_devassist"), "p2_riesgos": ("docs/matriz_riesgos.md", "e2_infrapilot"),
        "p3_cuaderno": ("docs/cuaderno_experimentos.md", "e3_pmo_copilot"), "p4_evaluacion": ("docs/evaluacion_prompts.md", "e1_devassist"),
        "p5_adr": ("docs/adr.md", "e2_infrapilot"), "p6_busqueda": ("docs/comparativa_busqueda.md", "e3_pmo_copilot"),
        "p7_ficha": ("docs/ficha_patron_agente.md", "e1_devassist"), "p8_especificacion": ("docs/especificacion_agente.md", "e3_pmo_copilot")}


def preparar():
    DEST.mkdir(exist_ok=True)
    azar, clave = random.Random(20261215), {}
    partes = []
    for equipo in ed.EQUIPOS:
        for c in ed.golden(equipo):
            ms = ORDEN[:]
            azar.shuffle(ms)
            partes.append(f"\n## {c['id']} · {c['entrada']}\nESPERADO: {c['esperado']}")
            for i, m in enumerate(ms):
                cod = f"{c['id']}-{chr(65 + i)}"
                clave[cod] = m
                r = json.loads((RESULTADOS / m / equipo / f"trazas/{c['id']}.json").read_text(encoding="utf8"))
                pasos = ", ".join(r["herramientas"]) or "ninguna"
                partes.append(f"[{cod}] ({pasos}; {r['motivo'][:40]}) " + re.sub(r"\s+", " ", r["respuesta"])[:6000])
    (DEST / "agente.md").write_text("\n".join(partes), encoding="utf8")
    for nombre, (doc, equipo) in DOCS.items():
        ms = ORDEN[:]
        azar.shuffle(ms)
        partes = []
        for i, m in enumerate(ms):
            cod = f"{nombre}-{chr(65 + i)}"
            clave[cod] = m
            partes.append(f"\n\n<<<<<< {cod} >>>>>>\n" + (RESULTADOS / m / equipo / doc).read_text(encoding="utf8"))
        (DEST / f"{nombre}.md").write_text("".join(partes), encoding="utf8")
    (DEST / "_clave.json").write_text(json.dumps(clave, indent=0), encoding="utf8")
    print(len(clave), "entregas codificadas")


if __name__ == "__main__":
    preparar()
