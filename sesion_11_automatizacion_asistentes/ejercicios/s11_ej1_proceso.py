"""Sesión 11 - Ejercicio 1: modelar un proceso AS-IS / TO-BE y medir la automatización.

    python sesion_11_automatizacion_asistentes/ejercicios/s11_ej1_proceso.py
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

Tipo = Literal["manual", "automatico", "ia"]


@dataclass
class Paso:
    nombre: str
    actor: str
    tipo: Tipo
    minutos: float
    control_humano: bool = False  # la persona revisa o aprueba en este paso


@dataclass
class Proceso:
    nombre: str
    pasos: list[Paso] = field(default_factory=list)


def tiempo_total(proceso: Proceso) -> float:
    """Suma de los minutos de todos los pasos."""
    return sum(paso.minutos for paso in proceso.pasos)


def porcentaje_automatizado(proceso: Proceso) -> float:
    """Porcentaje del tiempo en pasos «automatico» o «ia» (1 decimal). 0.0 si el proceso no tiene tiempo."""
    total = tiempo_total(proceso)
    if not total:
        return 0.0
    automatizado = sum(paso.minutos for paso in proceso.pasos if paso.tipo in ("automatico", "ia"))
    return round(100 * automatizado / total, 1)


def avisos(proceso: Proceso) -> list[str]:
    """Avisos de diseño del TO-BE:

    - «<paso>: paso de IA sin control humano posterior» si un paso «ia» no tiene después (o en él mismo)
      ningún paso con ``control_humano``.
    - «<paso>: control humano sin actor humano» si un paso con control humano tiene tipo distinto de «manual».
    """
    resultado: list[str] = []
    for i, paso in enumerate(proceso.pasos):
        if paso.control_humano and paso.tipo != "manual":
            resultado.append(f"{paso.nombre}: control humano sin actor humano")
        if paso.tipo == "ia" and not any(p.control_humano for p in proceso.pasos[i:]):
            resultado.append(f"{paso.nombre}: paso de IA sin control humano posterior")
    return resultado


def comparar(as_is: Proceso, to_be: Proceso) -> dict:
    """``{"antes": min, "despues": min, "ahorro_minutos", "ahorro_porcentaje" (1 decimal),
    "pasos_ia": n en el TO-BE, "controles_humanos": n en el TO-BE}``."""
    antes = tiempo_total(as_is)
    despues = tiempo_total(to_be)
    ahorro = antes - despues
    return {
        "antes": antes,
        "despues": despues,
        "ahorro_minutos": ahorro,
        "ahorro_porcentaje": round(100 * ahorro / antes, 1) if antes else 0.0,
        "pasos_ia": sum(1 for paso in to_be.pasos if paso.tipo == "ia"),
        "controles_humanos": sum(1 for paso in to_be.pasos if paso.control_humano),
    }


def a_mermaid(proceso: Proceso) -> str:
    """Diagrama ``flowchart LR`` con un nodo por paso (ids P1, P2…) unidos en orden.

    Forma según el tipo: manual ``P1["texto"]``, automatico ``P1[["texto"]]``, ia ``P1(["texto"])``.
    El texto es «nombre · actor · N min» y, si hay control humano, se añade « ✋».
    """
    plantillas = {
        "manual": '    {id}["{texto}"]',
        "automatico": '    {id}[["{texto}"]]',
        "ia": '    {id}(["{texto}"])',
    }
    lineas = ["flowchart LR"]
    for i, paso in enumerate(proceso.pasos, start=1):
        minutos = int(paso.minutos) if isinstance(paso.minutos, float) and paso.minutos.is_integer() else paso.minutos
        marca = " ✋" if paso.control_humano else ""
        texto = f"{paso.nombre} · {paso.actor} · {minutos} min{marca}"
        lineas.append(plantillas[paso.tipo].format(id=f"P{i}", texto=texto))
    for i in range(1, len(proceso.pasos)):
        lineas.append(f"    P{i} --> P{i + 1}")
    return "\n".join(lineas)


AS_IS = Proceso("Informe de estado semanal (AS-IS)", [
    Paso("Leer actas de la semana", "Jefa de proyecto", "manual", 40),
    Paso("Consultar backlog y calcular avance", "Jefa de proyecto", "manual", 30),
    Paso("Actualizar matriz de riesgos", "Jefa de proyecto", "manual", 20),
    Paso("Redactar informe", "Jefa de proyecto", "manual", 45),
    Paso("Revisar y enviar", "Jefa de proyecto", "manual", 10, control_humano=True),
])
TO_BE = Proceso("Informe de estado semanal (TO-BE)", [
    Paso("Extraer acciones y riesgos de las actas", "PMO Copilot", "ia", 2),
    Paso("Calcular avance del sprint", "Backlog", "automatico", 1),
    Paso("Redactar borrador con fuentes", "PMO Copilot", "ia", 2),
    Paso("Revisar, corregir y aprobar", "Jefa de proyecto", "manual", 20, control_humano=True),
    Paso("Enviar a dirección", "Correo", "automatico", 1),
])

if __name__ == "__main__":
    print(comparar(AS_IS, TO_BE))
    print("Avisos TO-BE:", avisos(TO_BE) or "ninguno")
    print(a_mermaid(TO_BE))
