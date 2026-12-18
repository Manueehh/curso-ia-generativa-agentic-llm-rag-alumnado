"""Práctica 11 · genera las tablas y diagramas de ``docs/proceso_as_is_to_be.md`` y ``docs/backlog_asistente.md``.

    python docs/anexos_p11/proceso_y_backlog.py

Las funciones son las de los ejercicios 1 (``Proceso``, ``Paso``, ``avisos``, ``comparar``, ``a_mermaid``) y 4
(``Historia``, ``priorizar``, ``planificar_sprints``, ``a_markdown``) de la sesión 11, copiadas aquí para que el
proyecto no dependa de los ficheros personales de ejercicios (lección de la práctica 7, como ``anexos_p10/matriz.py``).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

# ---------- Ejercicio 1: proceso AS-IS / TO-BE ----------

Tipo = Literal["manual", "automatico", "ia"]


@dataclass
class Paso:
    nombre: str
    actor: str
    tipo: Tipo
    minutos: float
    control_humano: bool = False


@dataclass
class Proceso:
    nombre: str
    pasos: list[Paso] = field(default_factory=list)


def tiempo_total(proceso: Proceso) -> float:
    return sum(p.minutos for p in proceso.pasos)


def porcentaje_automatizado(proceso: Proceso) -> float:
    total = tiempo_total(proceso)
    if not total:
        return 0.0
    return round(100 * sum(p.minutos for p in proceso.pasos if p.tipo in ("automatico", "ia")) / total, 1)


def avisos(proceso: Proceso) -> list[str]:
    resultado = []
    for i, paso in enumerate(proceso.pasos):
        if paso.control_humano and paso.tipo != "manual":
            resultado.append(f"{paso.nombre}: control humano sin actor humano")
        if paso.tipo == "ia" and not any(p.control_humano for p in proceso.pasos[i:]):
            resultado.append(f"{paso.nombre}: paso de IA sin control humano posterior")
    return resultado


def comparar(as_is: Proceso, to_be: Proceso) -> dict:
    antes, despues = tiempo_total(as_is), tiempo_total(to_be)
    return {"antes": antes, "despues": despues, "ahorro_minutos": antes - despues,
            "ahorro_porcentaje": round(100 * (antes - despues) / antes, 1) if antes else 0.0,
            "pasos_ia": sum(p.tipo == "ia" for p in to_be.pasos),
            "controles_humanos": sum(p.control_humano for p in to_be.pasos)}


def a_mermaid(proceso: Proceso) -> str:
    formas = {"manual": ('["', '"]'), "automatico": ('[["', '"]]'), "ia": ('(["', '"])')}
    lineas = ["flowchart LR"]
    for i, p in enumerate(proceso.pasos, start=1):
        texto = f"{p.nombre} · {p.actor} · {p.minutos:g} min" + (" ✋" if p.control_humano else "")
        apertura, cierre = formas[p.tipo]
        lineas.append(f"    P{i}{apertura}{texto}{cierre}")
    lineas += [f"    P{i} --> P{i + 1}" for i in range(1, len(proceso.pasos))]
    return "\n".join(lineas)


AS_IS = Proceso("Informe de estado semanal de Faro 2.0 (AS-IS)", [
    Paso("Localizar y leer el acta de la semana y la anterior", "Jefa de proyecto", "manual", 25),
    Paso("Extraer acciones con responsable y fecha", "Jefa de proyecto", "manual", 15),
    Paso("Actualizar estados del backlog según el acta", "Jefa de proyecto", "manual", 15),
    Paso("Calcular puntos comprometidos y completados del sprint", "Jefa de proyecto", "manual", 20),
    Paso("Actualizar riesgos: P, I, exposición y escalado", "Jefa de proyecto", "manual", 20),
    Paso("Calcular semáforo de plazo, coste y alcance", "Jefa de proyecto", "manual", 10),
    Paso("Redactar el informe con los 6 apartados", "Jefa de proyecto", "manual", 45),
    Paso("Revisar y enviar a dirección", "Jefa de proyecto", "manual", 10, control_humano=True),
])
TO_BE = Proceso("Informe de estado semanal de Faro 2.0 (TO-BE)", [
    Paso("Extraer acciones y riesgos del acta con fuentes", "PMO Copilot", "ia", 2),
    Paso("Calcular avance del sprint", "Sistema de seguimiento", "automatico", 1),
    Paso("Calcular exposición, escalado y semáforo", "Herramientas PMO", "automatico", 1),
    Paso("Proponer cambios de estado del backlog", "PMO Copilot", "ia", 1),
    Paso("Aprobar o rechazar cada cambio", "Jefa de proyecto", "manual", 5, control_humano=True),
    Paso("Aplicar los cambios aprobados", "Sistema de seguimiento", "automatico", 1),
    Paso("Redactar borrador del informe con fuentes", "PMO Copilot", "ia", 3),
    Paso("Revisar cifras y fuentes, corregir y aprobar", "Jefa de proyecto", "manual", 25, control_humano=True),
    Paso("Enviar a dirección", "Correo", "automatico", 1),
])

# ---------- Ejercicio 4: backlog priorizado y sprints ----------

ORDEN_MOSCOW = {"M": 0, "S": 1, "C": 2, "W": 3}


@dataclass
class Historia:
    id: str
    titulo: str
    valor: int
    esfuerzo: int
    moscow: Literal["M", "S", "C", "W"]


def puntuacion(h: Historia) -> float:
    return round(h.valor / h.esfuerzo, 2)


def priorizar(historias: list[Historia]) -> list[Historia]:
    return sorted(historias, key=lambda h: (ORDEN_MOSCOW[h.moscow], -puntuacion(h), h.id))


def planificar_sprints(historias: list[Historia], capacidad: int, max_sprints: int = 3) -> list[list[str]]:
    sprints: list[list[str]] = []
    ocupados: list[int] = []
    for h in priorizar(historias):
        if h.moscow == "W" or h.esfuerzo > capacidad:
            continue
        for i, usado in enumerate(ocupados):
            if usado + h.esfuerzo <= capacidad:
                sprints[i].append(h.id)
                ocupados[i] += h.esfuerzo
                break
        else:
            if len(sprints) < max_sprints:
                sprints.append([h.id])
                ocupados.append(h.esfuerzo)
    return sprints


def a_markdown(historias: list[Historia]) -> str:
    lineas = ["| Prioridad | Id | Historia | MoSCoW | Valor | Esfuerzo | Valor/esfuerzo |",
              "| --- | --- | --- | --- | --- | --- | --- |"]
    for n, h in enumerate(priorizar(historias), start=1):
        lineas.append(f"| {n} | {h.id} | {h.titulo} | {h.moscow} | {h.valor} | {h.esfuerzo} | {puntuacion(h):.2f} |")
    return "\n".join(lineas)


HISTORIAS = [
    Historia("PMO-01", "Confirmación humana con estado actual y actas antes de cambiar el backlog", 10, 3, "M"),
    Historia("PMO-02", "Interfaz con bienvenida transparente, fuentes y pasos del agente", 9, 3, "M"),
    Historia("PMO-03", "Borrador del informe de estado con los 6 apartados de ATL-PMO-009", 10, 5, "M"),
    Historia("PMO-04", "Bloquear el informe si una cifra no coincide con las herramientas", 9, 5, "M"),
    Historia("PMO-05", "Evaluación de extremo a extremo con línea base y medición final del ADR-004", 9, 5, "M"),
    Historia("PMO-06", "Filtro y prueba de datos de salud en respuestas e informe", 9, 3, "M"),
    Historia("PMO-07", "Registrar en la traza quién aprueba o rechaza cada acción", 7, 2, "M"),
    Historia("PMO-08", "Memoria de conversación de ventana y reinicio", 6, 3, "S"),
    Historia("PMO-09", "Crear desde la interfaz las historias que prepara el flujo", 7, 5, "S"),
    Historia("PMO-10", "Derivar a una persona cuando se pide o hay una queja", 5, 2, "S"),
    Historia("PMO-11", "Prueba de carga con 5 informes simultáneos", 6, 5, "M"),
    Historia("PMO-12", "Envío automático del informe por correo a dirección", 3, 5, "W"),
]
HECHAS_S11 = {"PMO-01", "PMO-02", "PMO-07", "PMO-09"}
CAPACIDAD, SPRINTS_COMPLETOS = 13, 2  # sesiones 12 y 13; la 14 (hasta las 10:45) no recibe historias nuevas

if __name__ == "__main__":
    print("## AS-IS\n\n```mermaid\n" + a_mermaid(AS_IS) + "\n```\n")
    print("## TO-BE\n\n```mermaid\n" + a_mermaid(TO_BE) + "\n```\n")
    print("Avisos del TO-BE:", avisos(TO_BE))
    print("Comparación:", comparar(AS_IS, TO_BE))
    print("Porcentaje automatizado:", porcentaje_automatizado(AS_IS), "→", porcentaje_automatizado(TO_BE), "\n")
    print("## Backlog priorizado\n\n" + a_markdown(HISTORIAS) + "\n")
    pendientes = [h for h in HISTORIAS if h.id not in HECHAS_S11]
    for numero, sprint in enumerate(planificar_sprints(pendientes, CAPACIDAD, SPRINTS_COMPLETOS), start=1):
        print(f"Sprint {numero}: {', '.join(sprint)}")
