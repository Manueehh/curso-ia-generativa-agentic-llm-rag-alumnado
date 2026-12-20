"""Caso de negocio de PMO Copilot (práctica 13, ejercicio 4 de la sesión 13) y su sensibilidad.

    python docs/anexos_p13/caso_negocio.py      # desde equipos/plantilla_proyecto; escribe salidas/caso_negocio.json

Fórmulas del ejercicio 4 (``s13_ej4_viabilidad.py``), copiadas aquí para que el anexo no dependa de los ejercicios.
Tiempos: mapa AS-IS/TO-BE de la sesión 11 (``docs/proceso_as_is_to_be.md``): 160 → 40 min por informe semanal,
con la revisión humana de 25 min ya descontada. El resto de números son supuestos del equipo (ver ``SUPUESTOS``).
"""

from __future__ import annotations

import json
import math
from dataclasses import asdict, dataclass
from pathlib import Path

SEMANAS_MES = 52 / 12
MINUTOS_AS_IS, MINUTOS_TO_BE = 160, 40
SUPUESTOS = {
    "coste_hora": "45 €/h: coste empresa de una jefa de proyecto (supuesto del equipo, sin dato de Atlántica)",
    "coste_implantacion": ("18 000 €: integración con la herramienta de seguimiento corporativa, alta en el inventario "
                           "de IA, piloto de 2 meses y formación (supuesto del equipo)"),
    "coste_operacion_mes": ("250 €/mes: cuota del servidor compartido de Faro-IA, mantenimiento del índice y del "
                            "conjunto dorado (supuesto del equipo)"),
    "jefes_de_proyecto": "6 en la PMO (supuesto del equipo); el piloto es solo Faro 2.0 (1 jefa de proyecto)",
}


@dataclass
class CasoNegocio:
    nombre: str
    horas_ahorradas_mes: float
    coste_hora: float
    coste_implantacion: float
    coste_operacion_mes: float
    riesgo: int          # 1 (bajo) a 5 (alto)
    madurez_datos: int   # 1 (no hay datos) a 5 (datos listos)


def beneficio_mensual(c: CasoNegocio) -> float:
    return round(c.horas_ahorradas_mes * c.coste_hora - c.coste_operacion_mes, 2)


def meses_recuperacion(c: CasoNegocio) -> float:
    beneficio = beneficio_mensual(c)
    if beneficio <= 0:
        return math.inf
    return math.ceil(round(c.coste_implantacion / beneficio * 10, 9)) / 10


def roi_primer_anio(c: CasoNegocio) -> float:
    return round((12 * beneficio_mensual(c) - c.coste_implantacion) / c.coste_implantacion * 100, 1)


def recomendacion(c: CasoNegocio) -> str:
    meses = meses_recuperacion(c)
    if meses <= 12 and c.riesgo <= 3 and c.madurez_datos >= 3:
        return "Adelante"
    if meses <= 24 and c.madurez_datos >= 2:
        return "Piloto acotado"
    return "No recomendado"


def caso(nombre: str, jefes: int, minutos_ahorrados: float) -> CasoNegocio:
    # Riesgo 2: asistente interno con revisión humana de todo lo que sale (riesgo mínimo según ATL-IA-003 §4).
    # Madurez 4: actas en Markdown y backlog con API, pero sin tiempos AS-IS medidos.
    horas = round(minutos_ahorrados / 60 * SEMANAS_MES * jefes, 2)
    return CasoNegocio(nombre, horas, 45, 18_000, 250, riesgo=2, madurez_datos=4)


ESCENARIOS = [
    caso("Piloto: solo Faro 2.0 (1 jefa de proyecto)", 1, MINUTOS_AS_IS - MINUTOS_TO_BE),
    caso("PMO completa (6 jefes de proyecto)", 6, MINUTOS_AS_IS - MINUTOS_TO_BE),
    caso("PMO completa si la revisión sube de 25 a 60 min", 6, MINUTOS_AS_IS - MINUTOS_TO_BE - 35),
    caso("PMO completa si el AS-IS real fuera de 100 min", 6, 100 - MINUTOS_TO_BE),
]


def fila(c: CasoNegocio) -> dict:
    meses = meses_recuperacion(c)
    return {**asdict(c), "beneficio_mensual": beneficio_mensual(c),
            "meses_recuperacion": None if math.isinf(meses) else meses,
            "roi_primer_anio": roi_primer_anio(c), "recomendacion": recomendacion(c)}


if __name__ == "__main__":
    filas = [fila(c) for c in ESCENARIOS]
    print("| Escenario | Horas/mes | Beneficio €/mes | Recuperación | ROI año 1 | Recomendación |")
    print("| --- | --- | --- | --- | --- | --- |")
    for f in filas:
        meses = "nunca" if f["meses_recuperacion"] is None else f"{f['meses_recuperacion']} meses"
        print(f"| {f['nombre']} | {f['horas_ahorradas_mes']} | {f['beneficio_mensual']} | {meses} | "
              f"{f['roi_primer_anio']} % | {f['recomendacion']} |")
    salida = Path(__file__).resolve().parents[2] / "salidas" / "caso_negocio.json"
    salida.parent.mkdir(exist_ok=True)
    salida.write_text(json.dumps({"supuestos": SUPUESTOS, "minutos_as_is": MINUTOS_AS_IS,
                                  "minutos_to_be": MINUTOS_TO_BE, "escenarios": filas},
                                 ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nGuardado en {salida}")
