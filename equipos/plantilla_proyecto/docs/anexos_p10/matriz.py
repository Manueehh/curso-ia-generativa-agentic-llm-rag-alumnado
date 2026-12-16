"""Práctica 10: matriz de decisión tecnológica del PMO Copilot (R3).

Funciones del ejercicio 4 de la sesión 10 (``normalizar_pesos``, ``puntuar``, ``ranking``, ``tabla``) copiadas aquí
para que la matriz se pueda regenerar desde la rama del equipo. Pesos y puntuaciones justificados en
``docs/matriz_decision.md``; la decisión, en ``docs/adr/ADR-004.md``.

    python docs/anexos_p10/matriz.py
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Opcion:
    nombre: str
    puntuaciones: dict[str, int]  # criterio → 1 a 5


def normalizar_pesos(pesos: dict[str, float]) -> dict[str, float]:
    if any(p < 0 for p in pesos.values()):
        raise ValueError("Los pesos no pueden ser negativos")
    total = sum(pesos.values())
    if total == 0:
        raise ValueError("La suma de los pesos no puede ser 0")
    return {criterio: round(p / total, 4) for criterio, p in pesos.items()}


def puntuar(opcion: Opcion, pesos: dict[str, float]) -> float:
    total = 0.0
    for criterio, peso in normalizar_pesos(pesos).items():
        if peso == 0:
            continue
        if criterio not in opcion.puntuaciones:
            raise ValueError(f"{opcion.nombre}: falta la puntuación de «{criterio}»")
        valor = opcion.puntuaciones[criterio]
        if not 1 <= valor <= 5:
            raise ValueError(f"{opcion.nombre}: la puntuación de «{criterio}» debe estar entre 1 y 5")
        total += peso * valor
    return round(total, 2)


def ranking(opciones: list[Opcion], pesos: dict[str, float]) -> list[tuple[str, float]]:
    return sorted(((o.nombre, puntuar(o, pesos)) for o in opciones), key=lambda par: (-par[1], par[0]))


def tabla(opciones: list[Opcion], pesos: dict[str, float]) -> str:
    normalizados = normalizar_pesos(pesos)
    filas = ["| Criterio | Peso | " + " | ".join(o.nombre for o in opciones) + " |",
             "| --- | --- | " + " | ".join("---" for _ in opciones) + " |"]
    for criterio, peso in normalizados.items():
        if peso == 0:
            continue
        filas.append(f"| {criterio} | {peso:.2f} | " + " | ".join(str(o.puntuaciones.get(criterio, "")) for o in opciones) + " |")
    filas.append("| **Total** | 1.00 | " + " | ".join(f"{puntuar(o, pesos):.2f}" for o in opciones) + " |")
    return "\n".join(filas)


# Pesos (1 a 3) por necesidades de Atlántica: ver la sección 2 de docs/matriz_decision.md.
PESOS = {"simplicidad": 2, "control": 3, "depuracion": 3, "rag": 1, "multiagente": 2, "ecosistema": 1, "estabilidad": 2}

# Puntuaciones (1 a 5) con su evidencia en la sección 3 de docs/matriz_decision.md.
OPCIONES = [
    Opcion("Sin framework", {"simplicidad": 5, "control": 3, "depuracion": 2, "rag": 3, "multiagente": 2,
                             "ecosistema": 2, "estabilidad": 5}),
    Opcion("LangGraph", {"simplicidad": 3, "control": 5, "depuracion": 4, "rag": 3, "multiagente": 5,
                         "ecosistema": 5, "estabilidad": 2}),
    Opcion("LlamaIndex", {"simplicidad": 3, "control": 2, "depuracion": 2, "rag": 5, "multiagente": 3,
                          "ecosistema": 4, "estabilidad": 2}),
    Opcion("LangGraph + núcleo propio", {"simplicidad": 3, "control": 5, "depuracion": 4, "rag": 3, "multiagente": 5,
                                         "ecosistema": 4, "estabilidad": 4}),
]

if __name__ == "__main__":
    print(tabla(OPCIONES, PESOS))
    print("\nRanking:", ranking(OPCIONES, PESOS))
