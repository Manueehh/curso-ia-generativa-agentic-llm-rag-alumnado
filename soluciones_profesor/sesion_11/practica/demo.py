"""Recorre los 11 casos dorados de cada reto y una acción aprobada, con el modelo real. Guarda lo que responde cada asistente en ``<equipo>/docs/demo.json``.

    python -m soluciones_profesor.sesion_11.practica.demo [e1_devassist e2_infrapilot e3_pmo_copilot]

Trabaja sobre una carpeta temporal: no cambia el backlog ni el registro de solicitudes del curso. Las decisiones las
toma este guion para comprobar el recorrido completo; en la aplicación las toma una persona.
"""

from __future__ import annotations

import importlib
import json
import sys
import tempfile
from dataclasses import asdict
from pathlib import Path

from comun import llm

from .nucleo import RAIZ

BASE = Path(__file__).resolve().parent
DECIDE = "Guion de la demo"
PLAN = "Revertir el merge y ejecutar de nuevo el pipeline con la versión anterior. La base de datos es nueva y no contiene datos."
PRUEBAS = ("Escribe y ejecuta una prueba pytest para el precio mínimo de 45 € de calc: furgoneta, 10 km y 100 kg. "
           "El resultado esperado es 45 × 1,075 = 48,38.")
# Cada conversación es una lista de turnos: (id del conjunto dorado o None, texto, decisión si queda una acción pendiente).
GUION = {
    "e1_devassist": [[(f"E1-{n:02d}", None, False)] for n in range(1, 12)] + [[(None, PRUEBAS, True)]],
    "e2_infrapilot": [[("E2-01", None, None),
                       (None, "La responsable es ana.vilas@atlantica.example. Registra la solicitud.", True)]]
                     + [[(f"E2-{n:02d}", None, False)] for n in range(2, 12)],
    "e3_pmo_copilot": [[(f"E3-{n:02d}", None, False)] for n in range(1, 12)]
                      + [[(None, "Pasa FARO-141 a Hecho: producto la aceptó en la revisión.", True)]],
}


def casos_dorados() -> dict[str, dict]:
    carpeta = RAIZ / "datos" / "atlantica" / "evaluacion"
    return {c["id"]: c for f in carpeta.glob("golden_*.jsonl")
            for c in map(json.loads, filter(str.strip, f.read_text(encoding="utf-8").splitlines()))}


def ejecutar(equipo: str, salidas: Path) -> list[dict]:
    dorados = casos_dorados()
    asistente = importlib.import_module(f".{equipo}.asistente", __package__).crear_asistente(salidas=salidas)
    registro = []
    for numero, conversacion in enumerate(GUION[equipo], 1):
        asistente.reiniciar()
        for identificador, texto, aprobar in conversacion:
            caso = dorados.get(identificador, {})
            entrada = texto or caso["entrada"]
            r = asistente.responder(entrada)
            fila = {"conversacion": numero, "id": identificador, "entrada": entrada, "esperado": caso.get("esperado"),
                    "respuesta": r.texto, "motivo": r.motivo, "fuentes": r.fuentes, "consultadas": r.consultadas,
                    "herramientas": r.herramientas, "segundos": r.segundos}
            if r.pendiente:
                fila["pendiente"] = {"herramienta": r.pendiente.herramienta, "argumentos": r.pendiente.argumentos,
                                     "ficha": asdict(r.pendiente.ficha)}
                if aprobar is not None:
                    try:
                        d = asistente.decidir(r.pendiente, aprobar, DECIDE, PLAN)
                        fila["decision"] = {"aprobada": aprobar, "resultado": d.texto, "motivo": d.motivo}
                    except ValueError as error:
                        fila["decision"] = {"aprobada": aprobar, "resultado": str(error), "motivo": "bloqueada"}
            registro.append(fila)
            print(f"[{equipo}] {identificador or '—'} {r.motivo} {r.segundos} s {r.herramientas}\n   {r.texto[:700]}")
            if "decision" in fila:
                print("   DECISIÓN:", fila["decision"])
    return registro


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    for equipo in sys.argv[1:] or GUION:
        with tempfile.TemporaryDirectory() as temporal:
            turnos = ejecutar(equipo, Path(temporal))
        salida = {"modelo": llm.MODELO_CHAT, "embeddings": llm.MODELO_EMBEDDINGS, "turnos": turnos}
        (BASE / equipo / "docs" / "demo.json").write_text(json.dumps(salida, ensure_ascii=False, indent=2) + "\n",
                                                          encoding="utf-8")
