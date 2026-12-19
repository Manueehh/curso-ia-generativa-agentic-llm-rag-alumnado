"""Genera ``proceso_as_is_to_be.md`` y ``backlog_asistente.md`` de cada equipo a partir de su ``plan.py``.

    python -m soluciones_profesor.sesion_11.practica.documentos [--comprobar]

Los totales, los diagramas, la prioridad y los sprints salen de los ejercicios 1 y 4: no se escriben a mano.
Con ``--comprobar`` no escribe nada y termina con error si algún documento no coincide con su ``plan.py``.
"""

from __future__ import annotations

import importlib
import sys
from dataclasses import dataclass, replace
from pathlib import Path

from .nucleo import ej1, ej4

BASE = Path(__file__).resolve().parent
EQUIPOS = {"e1_devassist": "DevAssist", "e2_infrapilot": "InfraPilot", "e3_pmo_copilot": "PMO Copilot"}

# 1 punto ≈ 1 hora de una persona. Equipos de cuatro.
CAPACIDAD_S12 = 8   # retos 1 y 2 de la práctica 12: (70 + 56) min × 4 personas = 8,4 h
CAPACIDAD_S13 = 5   # parte 1 de la práctica 13: 45 min × 4 personas = 3 h, más 30 min por persona de preparación previa
CAPACIDAD_S14 = 3   # 100 min × 4 personas = 6,7 h, menos 25 min por persona para la entrega y 2 h para corregir fallos


@dataclass
class HistoriaEquipo:
    id: str
    titulo: str
    criterios: list[str]
    valor: int
    esfuerzo: int
    moscow: str
    tipo: str               # funcional, evaluación o seguridad
    entrega_s12: bool = False  # la exige la práctica 12
    motivo: str = ""        # solo para las «W»

    def para_ejercicio(self):
        return ej4.Historia(self.id, self.titulo, self.valor, self.esfuerzo, self.moscow)


def numero(valor: float) -> str:
    return str(int(valor)) if float(valor).is_integer() else f"{valor}".replace(".", ",")


def tabla_pasos(proceso) -> str:
    filas = [f"| {i} | {p.nombre}{' ✋' if p.control_humano else ''} | {p.actor} | {p.tipo} | {numero(p.minutos)} |"
             for i, p in enumerate(proceso.pasos, 1)]
    return "\n".join(["| N.º | Paso | Responsable | Tipo | Minutos |", "| ---: | --- | --- | --- | ---: |", *filas,
                      f"| | **Total** | | | **{numero(ej1.tiempo_total(proceso))}** |"])


def con_revision(proceso, factor: float):
    """El mismo proceso si los controles humanos tardaran ``factor`` veces lo previsto."""
    return replace(proceso, pasos=[replace(p, minutos=p.minutos * factor) if p.control_humano else p for p in proceso.pasos])


def documento_proceso(nombre: str, plan) -> str:
    as_is, to_be = plan.AS_IS, plan.TO_BE
    c, doble = ej1.comparar(as_is, to_be), ej1.comparar(as_is, con_revision(to_be, 2))
    revision = sum(p.minutos for p in to_be.pasos if p.control_humano)
    limite = (revision + c["ahorro_minutos"]) / revision
    avisos = ej1.avisos(to_be)
    ficha = "\n".join(f"| {k} | {v} |" for k, v in plan.PROCESO.items())
    supuestos = "\n".join(f"{i}. {s}" for i, s in enumerate(plan.SUPUESTOS, 1))
    return f"""# Proceso AS-IS / TO-BE · {nombre}

> Sesión 11. **Los minutos son estimaciones nuestras, sin cronometrar.** Antes de usarlos en un caso de negocio hay que medir el proceso actual con quien lo hace. Documento generado desde `plan.py`.

## 1. Proceso

| Elemento | Valor |
| --- | --- |
{ficha}

Solo se cuenta el tiempo de trabajo, no las esperas. Rectángulo: manual. Doble borde: automático. Bordes redondeados: IA. ✋: control humano.

## 2. AS-IS

{tabla_pasos(as_is)}

```mermaid
{ej1.a_mermaid(as_is)}
```

## 3. TO-BE con el asistente

{tabla_pasos(to_be)}

```mermaid
{ej1.a_mermaid(to_be)}
```

Avisos del TO-BE: {'; '.join(avisos) or 'ninguno (`avisos(to_be) == []`)'}.

{plan.CUBIERTO}

## 4. Comparación

| Antes (min) | Después (min) | Ahorro (min) | Ahorro (%) | Pasos de IA | Controles humanos |
| ---: | ---: | ---: | ---: | ---: | ---: |
| {numero(c['antes'])} | {numero(c['despues'])} | {numero(c['ahorro_minutos'])} | {numero(c['ahorro_porcentaje'])} % | {c['pasos_ia']} | {c['controles_humanos']} |

El resultado depende sobre todo de la revisión humana, que ocupa {numero(revision)} de los {numero(c['despues'])} minutos del TO-BE:

- Si los controles humanos tardan el doble, el ahorro baja del {numero(c['ahorro_porcentaje'])} % al {numero(doble['ahorro_porcentaje'])} %.
- Si tardan {numero(round(limite, 1))} veces lo previsto, no hay ahorro.

## 5. Supuestos

{supuestos}
"""


def planificar(historias: list[HistoriaEquipo]) -> tuple[list[str], list[str], list[str]]:
    """Tres sprints con capacidad distinta. ``planificar_sprints`` admite una sola capacidad, así que se llama tres veces:
    lo que exige la práctica 12, el resto de las «M» (lo que exige la práctica 13) y, por último, las demás."""
    s12 = ej4.planificar_sprints([h.para_ejercicio() for h in historias if h.entrega_s12], CAPACIDAD_S12, 1)
    s13 = ej4.planificar_sprints([h.para_ejercicio() for h in historias if not h.entrega_s12 and h.moscow == "M"], CAPACIDAD_S13, 1)
    s14 = ej4.planificar_sprints([h.para_ejercicio() for h in historias if h.moscow != "M"], CAPACIDAD_S14, 1)
    return (s12 or [[]])[0], (s13 or [[]])[0], (s14 or [[]])[0]


def documento_backlog(nombre: str, plan) -> str:
    historias: list[HistoriaEquipo] = plan.HISTORIAS
    por_id = {h.id: h for h in historias}
    detalle = "\n".join(f"| {h.id} | {h.titulo} | {'<br>'.join(h.criterios)} | {h.moscow} | {h.valor} | {h.esfuerzo} | {h.tipo} |"
                        for h in historias)
    s12, s13, s14 = planificar(historias)
    puntos = [sum(por_id[i].esfuerzo for i in s) for s in (s12, s13, s14)]
    despues = [h.id for h in ej4.priorizar([h.para_ejercicio() for h in historias if h.moscow != "W"]) if h.id not in s12 + s13 + s14]
    libre = ej4.planificar_sprints([h.para_ejercicio() for h in historias], CAPACIDAD_S12, 1)[0]
    principal = next(h.id for h in historias if h.entrega_s12 and h.tipo == "funcional")
    fuera = "\n".join(f"| {h.id} | {h.motivo} |" for h in historias if h.moscow == "W")
    hecho = "\n".join(f"- {t}" for t in plan.ENTREGADO)
    return f"""# Backlog del asistente · {nombre}

> Sesión 11. Priorizado y planificado con el ejercicio 4. M: imprescindible. S: importante. C: si da tiempo. W: fuera de esta versión. Documento generado desde `plan.py`.

Entregado hoy en el primer incremento, por lo que no está en la lista:

{hecho}

## 1. Historias

| Id | Historia | Criterios de aceptación | MoSCoW | Valor (1-10) | Esfuerzo (puntos) | Tipo |
| --- | --- | --- | --- | ---: | ---: | --- |
{detalle}

## 2. Backlog priorizado

{ej4.a_markdown([h.para_ejercicio() for h in historias])}

## 3. Plan de sprints hasta el Demo Day

Un punto equivale, más o menos, a una hora de una persona.

| Sprint | Sesión | Capacidad (puntos) | Historias | Puntos usados |
| --- | --- | ---: | --- | ---: |
| 1 | 12 (viernes 18/12) | {CAPACIDAD_S12} | {', '.join(s12)} | {puntos[0]} |
| 2 | 13 (lunes 21/12) | {CAPACIDAD_S13} | {', '.join(s13)} | {puntos[1]} |
| 3 | 14 (martes 22/12, hasta las 10:45) | {CAPACIDAD_S14} | {', '.join(s14)} | {puntos[2]} |

- **Capacidad.** Sesión 12: los dos retos suman 126 minutos, 8,4 horas entre cuatro personas. Sesión 13: 45 minutos con el asistente del equipo, 3 horas entre cuatro, más 30 minutos por persona para escribir los casos nuevos antes de clase. Sesión 14: 100 minutos, 6,7 horas, menos 25 minutos por persona para la etiqueta `v1.0`, el verificador y el ensayo, y menos 2 horas para corregir lo que falle en la evaluación.
- **Corrección del orden automático.** Solo por prioridad, el primer sprint sería {', '.join(libre)}. {principal} quedaría fuera, aunque la práctica 12 lo exige ese día y la validación depende de él. El algoritmo no conoce las dependencias, así que las historias de la práctica 12 se planifican primero.
- **La evaluación, antes de la demo.** La práctica 13 exige los 30 casos, la línea base y los ataques, así que todas las *Must* acaban el lunes. {', '.join(s14)} solo se hace si la evaluación no descubre fallos más urgentes.
- **Sin margen.** Los dos primeros sprints están llenos. Si {principal} se retrasa, se recorta su alcance, no la evaluación ni la seguridad. Al acabar la sesión 12 hay que comparar los puntos previstos con los reales.
- **Después del Demo Day:** {', '.join(despues)}. La práctica 13 ya mide la carga con 1, 4 y 8 usuarios; la historia de doce personas la amplía.

## 4. Fuera de alcance (*Won't*)

| Id | Motivo |
| --- | --- |
{fuera}
"""


def documentos(equipo: str) -> dict[Path, str]:
    plan = importlib.import_module(f".{equipo}.plan", __package__)
    docs = BASE / equipo / "docs"
    return {docs / "proceso_as_is_to_be.md": documento_proceso(EQUIPOS[equipo], plan),
            docs / "backlog_asistente.md": documento_backlog(EQUIPOS[equipo], plan)}


def main(comprobar: bool) -> int:
    distintos = 0
    for equipo in EQUIPOS:
        for ruta, texto in documentos(equipo).items():
            if comprobar:
                if not ruta.is_file() or ruta.read_text(encoding="utf-8") != texto:
                    distintos += 1
                    print(f"No coincide con plan.py: {ruta.relative_to(BASE)}")
            else:
                ruta.write_text(texto, encoding="utf-8", newline="\n")
                print(f"Escrito: {ruta.relative_to(BASE)}")
    return distintos


if __name__ == "__main__":
    sys.exit(1 if main("--comprobar" in sys.argv[1:]) else 0)
