"""Práctica 1 · Reto 2: clasificar los 6 casos de PMO con el modelo y compararlos con la ficha del equipo.

Colócalo en la misma carpeta que s01_ej1_clasificacion.py y el ejercicio 2, y ejecútalo:
    python clasificar_casos_pmo.py
Imprime la tabla Markdown para pegar en docs/clasificacion_casos.md.
"""

from __future__ import annotations

import importlib
from pathlib import Path

# Carga el ejercicio 2 sin depender del nombre exacto del fichero (s01_ej2_*.py)
_ej2_fichero = next(Path(__file__).resolve().parent.glob("s01_ej2_*.py"))
ej2 = importlib.import_module(_ej2_fichero.stem)

CASOS = {
    "P1": "Predecir qué proyectos en curso van a incumplir su próximo hito, a partir del histórico de 120 proyectos "
          "cerrados (avance, horas imputadas, cambios de alcance, rotación del equipo y si cumplieron o no).",
    "P2": "Asignar las tareas del sprint a las personas del equipo respetando su disponibilidad, sus habilidades y la "
          "capacidad máxima de cada una, minimizando el retraso total.",
    "P3": "Agrupar las 3.000 incidencias y riesgos registrados en los proyectos de los dos últimos años para descubrir "
          "problemas recurrentes, sin categorías definidas de antemano.",
    "P4": "Redactar el informe de estado semanal de cada proyecto para dirección a partir del backlog, las actas de la "
          "semana y los indicadores de avance.",
    "P5": "Digitalizar las fotos de las pizarras kanban y de los diagramas dibujados a mano en las reuniones "
          "presenciales, extrayendo las tarjetas y su columna (pendiente, en curso, hecho).",
    "P6": "Tras cada reunión, leer el acta, crear las historias de usuario en el gestor de backlog, asignar "
          "responsables y fechas, y avisar por correo a cada persona de lo que tiene pendiente.",
}

FICHA_EQUIPO = {
    "P1": {"paradigma": "ml_supervisado"},
    "P2": {"paradigma": "reglas_optimizacion"},
    "P3": {"paradigma": "ml_no_supervisado"},
    "P4": {"paradigma": "ia_generativa"},
    "P5": {"paradigma": "deep_learning_vision"},
    "P6": {"paradigma": "agente"},
}


def main() -> None:
    automatica: dict[str, dict] = {}
    for id_caso, texto in CASOS.items():
        try:
            automatica[id_caso] = ej2.clasificar_con_llm(texto).model_dump()
        except Exception as error:  # noqa: BLE001 - seguimos con el resto de casos
            print(f"{id_caso}: ERROR {error}")

    print("| Caso | Equipo | Modelo | Tipo de modelo (modelo) | ¿Coincide? |")
    print("| --- | --- | --- | --- | --- |")
    for id_caso in CASOS:
        equipo = FICHA_EQUIPO[id_caso]["paradigma"]
        modelo = automatica.get(id_caso, {})
        paradigma = modelo.get("paradigma", "ERROR")
        coincide = "Sí" if paradigma == equipo else "**No**"
        tipo = str(modelo.get("tipo_modelo", "")).replace("|", "\\|")
        print(f"| {id_caso} | `{equipo}` | `{paradigma}` | {tipo} | {coincide} |")

    r = ej2.comparar(FICHA_EQUIPO, automatica)
    print(f"\nCoincidencias: {r['coincidencias']} de {r['total']} ({r['porcentaje']} %)")
    print("Discrepancias:", ", ".join(r["discrepancias"]) or "ninguna")

    print("\nJustificaciones del modelo:")
    for id_caso, datos in automatica.items():
        print(f"- {id_caso}: {datos['justificacion']}")


if __name__ == "__main__":
    main()