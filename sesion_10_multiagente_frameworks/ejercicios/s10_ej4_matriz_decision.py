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
    if any(peso < 0 for peso in pesos.values()):
        raise ValueError("Los pesos no pueden ser negativos")
    total = sum(pesos.values())
    if total <= 0:
        raise ValueError("La suma de los pesos debe ser mayor que 0")
    return {criterio: round(peso / total, 4) for criterio, peso in pesos.items()}


def puntuar(opcion: Opcion, pesos: dict[str, float]) -> float:
    """Suma ponderada (pesos normalizados) de las puntuaciones, con 2 decimales.
    ``ValueError`` si falta la puntuación de algún criterio con peso o alguna está fuera de 1-5."""
    pesos_norm = normalizar_pesos(pesos)
    total = 0.0
    for criterio, peso in pesos_norm.items():
        if peso == 0:
            continue
        if criterio not in opcion.puntuaciones:
            raise ValueError(f"Falta la puntuación del criterio: {criterio}")
        valor = opcion.puntuaciones[criterio]
        if not 1 <= valor <= 5:
            raise ValueError(f"Puntuación fuera de rango (1-5) para {criterio}: {valor}")
        total += valor * peso
    return round(total, 2)


def ranking(opciones: list[Opcion], pesos: dict[str, float]) -> list[tuple[str, float]]:
    """``(nombre, puntuación)`` de mayor a menor; a igual puntuación, por nombre."""
    resultados = [(opcion.nombre, puntuar(opcion, pesos)) for opcion in opciones]
    return sorted(resultados, key=lambda item: (-item[1], item[0]))


def tabla(opciones: list[Opcion], pesos: dict[str, float]) -> str:
    """Tabla Markdown: cabecera «| Criterio | Peso | <opción 1> | ... |», una fila por criterio con peso
    (peso normalizado con 2 decimales) y una última fila «| **Total** | 1.00 | <puntuaciones> |»."""
    pesos_norm = normalizar_pesos(pesos)
    totales = [f"{puntuar(opcion, pesos):.2f}" for opcion in opciones]
    nombres = " | ".join(opcion.nombre for opcion in opciones)
    separadores = " | ".join("---" for _ in opciones)
    lineas = [
        f"| Criterio | Peso | {nombres} |",
        f"| --- | --- | {separadores} |",
    ]
    for criterio, peso in pesos_norm.items():
        if peso == 0:
            continue
        valores = " | ".join(str(opcion.puntuaciones[criterio]) for opcion in opciones)
        lineas.append(f"| {criterio} | {peso:.2f} | {valores} |")
    lineas.append(f"| **Total** | 1.00 | {' | '.join(totales)} |")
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
