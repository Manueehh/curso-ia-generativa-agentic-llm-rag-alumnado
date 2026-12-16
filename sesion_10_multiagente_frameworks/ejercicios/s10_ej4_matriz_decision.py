"""Sesión 10 - Ejercicio 4: matriz de decisión tecnológica ponderada."""

from __future__ import annotations

from dataclasses import dataclass

CRITERIOS = {
    "simplicidad": "Menos piezas y dependencias",
    "control": "Control fino del flujo y del prompt",
    "depuracion": "Facilidad para trazar y depurar",
    "rag": "Soporte para ingesta y recuperación",
    "multiagente": "Soporte para flujos con estado y varios agentes",
    "ecosistema": "Integraciones, documentación y comunidad",
    "estabilidad": "Estabilidad de la API entre versiones",
}


@dataclass
class Opcion:
    nombre: str
    puntuaciones: dict[str, int]  # criterio → 1 a 5


def normalizar_pesos(pesos: dict[str, float]) -> dict[str, float]:
    """Pesos divididos por su suma (redondeados a 4 decimales). ``ValueError`` si algún peso es negativo o la suma es 0."""
    if any(p < 0 for p in pesos.values()):
        raise ValueError("Los pesos no pueden ser negativos")
    total = sum(pesos.values())
    if total == 0:
        raise ValueError("La suma de los pesos no puede ser 0")
    return {criterio: round(p / total, 4) for criterio, p in pesos.items()}


def puntuar(opcion: Opcion, pesos: dict[str, float]) -> float:
    """Suma ponderada (pesos normalizados) de las puntuaciones, con 2 decimales.
    ``ValueError`` si falta la puntuación de algún criterio con peso o alguna está fuera de 1-5."""
    total = 0.0
    for criterio, peso in normalizar_pesos(pesos).items():
        if peso == 0:
            continue
        if criterio not in opcion.puntuaciones:
            raise ValueError(f"{opcion.nombre}: falta la puntuación de {criterio}")
        puntuacion = opcion.puntuaciones[criterio]
        if not 1 <= puntuacion <= 5:
            raise ValueError(f"{opcion.nombre}: la puntuación de {criterio} debe estar entre 1 y 5")
        total += peso * puntuacion
    return round(total, 2)


def ranking(opciones: list[Opcion], pesos: dict[str, float]) -> list[tuple[str, float]]:
    """``(nombre, puntuación)`` de mayor a menor; a igual puntuación, por nombre."""
    puntuadas = [(o.nombre, puntuar(o, pesos)) for o in opciones]
    return sorted(puntuadas, key=lambda par: (-par[1], par[0]))


def tabla(opciones: list[Opcion], pesos: dict[str, float]) -> str:
    """Tabla Markdown: cabecera «| Criterio | Peso | <opción 1> | ... |», una fila por criterio con peso
    (peso normalizado con 2 decimales) y una última fila «| **Total** | 1.00 | <puntuaciones> |»."""
    normalizados = normalizar_pesos(pesos)
    lineas = ["| Criterio | Peso | " + " | ".join(o.nombre for o in opciones) + " |",
              "| --- | --- | " + " | ".join("---" for _ in opciones) + " |"]
    for criterio, peso in normalizados.items():
        if peso == 0:
            continue
        valores = " | ".join(str(o.puntuaciones.get(criterio, "—")) for o in opciones)
        lineas.append(f"| {criterio} | {peso:.2f} | {valores} |")
    totales = " | ".join(f"{puntuar(o, pesos):.2f}" for o in opciones)
    lineas.append(f"| **Total** | 1.00 | {totales} |")
    return "\n".join(lineas)


OPCIONES_EJEMPLO = [
    Opcion("Sin framework", {"simplicidad": 5, "control": 5, "depuracion": 4, "rag": 2, "multiagente": 2, "ecosistema": 2, "estabilidad": 5}),
    Opcion("LangGraph", {"simplicidad": 3, "control": 4, "depuracion": 4, "rag": 3, "multiagente": 5, "ecosistema": 5, "estabilidad": 3}),
    Opcion("LlamaIndex", {"simplicidad": 3, "control": 3, "depuracion": 3, "rag": 5, "multiagente": 3, "ecosistema": 4, "estabilidad": 3}),
]

if __name__ == "__main__":
    pesos = {"simplicidad": 2, "control": 2, "depuracion": 2, "rag": 3, "multiagente": 1, "ecosistema": 1, "estabilidad": 1}
    print(tabla(OPCIONES_EJEMPLO, pesos))
    print("\nRanking:", ranking(OPCIONES_EJEMPLO, pesos))
