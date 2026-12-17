"""Sesión 11 - Ejercicio 4: priorizar el backlog del asistente y planificar sprints."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

ORDEN_MOSCOW = {"M": 0, "S": 1, "C": 2, "W": 3}  # Must, Should, Could, Won't


@dataclass
class Historia:
    id: str
    titulo: str
    valor: int        # 1 a 10
    esfuerzo: int     # puntos: 1, 2, 3, 5, 8, 13
    moscow: Literal["M", "S", "C", "W"]


def puntuacion(h: Historia) -> float:
    """Valor / esfuerzo con 2 decimales."""
    return round(h.valor / h.esfuerzo, 2)


def priorizar(historias: list[Historia]) -> list[Historia]:
    """Orden: MoSCoW (M, S, C, W), después mayor puntuación y, a igualdad, id ascendente."""
    return sorted(historias, key=lambda h: (ORDEN_MOSCOW[h.moscow], -puntuacion(h), h.id))


def planificar_sprints(historias: list[Historia], capacidad: int, max_sprints: int = 3) -> list[list[str]]:
    """Reparte las historias priorizadas (sin las «W») en sprints de ``capacidad`` puntos.

    Recorre las historias en orden de prioridad; cada una va al primer sprint con hueco
    (creando uno nuevo si hace falta, hasta ``max_sprints``). Una historia más grande que la
    capacidad o que no cabe en ningún sprint se queda fuera. Devuelve listas de ids.
    """
    sprints: list[list[Historia]] = []
    for historia in priorizar([h for h in historias if h.moscow != "W"]):
        if historia.esfuerzo > capacidad:
            continue
        for sprint in sprints:
            if sum(h.esfuerzo for h in sprint) + historia.esfuerzo <= capacidad:
                sprint.append(historia)
                break
        else:
            if len(sprints) < max_sprints:
                sprints.append([historia])
    return [[h.id for h in sprint] for sprint in sprints]


def a_markdown(historias: list[Historia]) -> str:
    """Tabla priorizada: | Prioridad | Id | Historia | MoSCoW | Valor | Esfuerzo | Valor/esfuerzo |"""
    lineas = ["| Prioridad | Id | Historia | MoSCoW | Valor | Esfuerzo | Valor/esfuerzo |",
              "| --- | --- | --- | --- | --- | --- | --- |"]
    for i, h in enumerate(priorizar(historias), 1):
        lineas.append(f"| {i} | {h.id} | {h.titulo} | {h.moscow} | {h.valor} | {h.esfuerzo} | {puntuacion(h):.2f} |")
    return "\n".join(lineas)
