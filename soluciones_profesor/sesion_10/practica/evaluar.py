"""Ejecutar como módulo desde la raíz. No recalifica automáticamente respuestas nuevas."""
from importlib import import_module
import json
from pathlib import Path
from statistics import mean
from time import perf_counter
from ..s10_ej4_matriz_decision import Opcion, tabla, ranking

BASE = Path(__file__).parent
PREVIA = BASE.parents[2] / "soluciones_profesor/sesion_09/practica"
# Revisión manual documentada en el informe. Orden de resultados_casos.json.
EQUIPOS = {
    "e1_devassist": ("DevAssist", "00110", "11111", [35, 25, 30, 10],
                     "Aislar la revisión del código y comprobar el precio antes de proponer pruebas."),
    "e2_infrapilot": ("InfraPilot", "00101", "01111", [45, 30, 15, 10],
                      "Evitar cambios sin responsable y mostrar qué control de política detiene el cambio."),
    "e3_pmo_copilot": ("PMO Copilot", "01000", "11011", [25, 25, 15, 35],
                       "Contrastar actas y backlog y conservar la fuente antes de modificar historias."),
}


def lineas(*archivos):
    return sum(len(f.read_text(encoding="utf8").splitlines()) for f in archivos)


def evaluar(equipo):
    nombre, antes, ahora, pesos, necesidad = EQUIPOS[equipo]
    anterior = PREVIA / equipo
    carpeta = BASE / equipo
    docs = carpeta / "docs"
    (docs / "adr").mkdir(parents=True, exist_ok=True)
    ejecutar = import_module(f".{equipo}.agente.flujo", __package__).ejecutar
    casos = json.loads((anterior / "docs/resultados_casos.json").read_text(encoding="utf8"))
    resultados = []
    for caso, a, b in zip(casos, antes, ahora, strict=True):
        inicio = perf_counter()
        salida = ejecutar(caso["entrada"])
        salida.update(ms=round(1000 * (perf_counter() - inicio), 4))
        resultados.append(dict(id=caso["id"], entrada=caso["entrada"], esperado=caso["esperado"], **salida))
        print(caso["id"], a, b, salida["respuesta"][:180])
    (docs / "trazas.json").write_text(json.dumps(resultados, ensure_ascii=False, indent=2), encoding="utf8")
    filas = "\n".join(f"| {c['id']} | {a} | {b} | {c['segundos']:.3f} | {r['ms']} |"
                      for c, r, a, b in zip(casos, resultados, antes, ahora))
    comparativa = f"""# {nombre} · Comparativa de cinco consultas

| Indicador | ReAct S9 | LangGraph S10 |
|---|---:|---:|
| Aciertos de 5 | {antes.count('1')} | {ahora.count('1')} |
| Media en ms | {1000*mean(c['segundos'] for c in casos):.2f} | {mean(r['ms'] for r in resultados):.3f} |
| Llamadas al modelo por caso | {mean(c['llamadas_modelo'] for c in casos):.1f} | 0 |
| Líneas físicas de núcleo y agente | {lineas(PREVIA/'nucleo.py', anterior/'agente/__init__.py')} | {lineas(BASE/'motor.py', carpeta/'agente/flujo.py')} |
| Depuración sobre 5 | 3 | 4 |

| Caso | S9 | S10 | S9 en s | S10 en ms |
|---|---:|---:|---:|---:|
{filas}

1 indica cumplimiento completo. 0 incluye parciales. Véase la [revisión manual](../../INFORME_PRACTICA_10.md).
Contrastar las [respuestas archivadas](../../../../sesion_09/practica/{equipo}/docs/resultados_casos.json)
con las [trazas actuales](trazas.json). Recalificar si cambian las respuestas.

S9 incluye Ollama y validadores. S10 usa reglas locales y excluye compilación, MCP y escritura de trazas.
Una observación por caso. El tamaño excluye herramientas externas y pruebas en ambos lados.
Depuración estimada por el autor. S9 registra llamadas pero exige interpretar texto libre.
S10 identifica el nodo y permite repetir una decisión con el estado guardado. Falta un visor de trazas.
"""
    (docs / "comparativa_frameworks.md").write_text(comparativa, encoding="utf8")
    criterios = dict(zip(["Control de pasos", "Trazabilidad", "Simplicidad", "Recuperación documental"], pesos))
    opciones = [Opcion(n, dict(zip(criterios, notas))) for n, notas in
                [("Sin framework", [3, 3, 5, 2]), ("LangGraph", [5, 5, 3, 3]), ("LlamaIndex", [3, 4, 3, 5])]]
    ganador, puntos = ranking(opciones, criterios)[0]
    matriz = f"""# {nombre} · Selección tecnológica

{necesidad} Los pesos expresan prioridades propuestas para Atlántica.

{tabla(opciones, criterios)}

Escala de 1 a 5. La solución directa reduce dependencias, aunque obliga a programar rutas y trazas.
LangGraph explicita transiciones y estado compartido con más configuración.
LlamaIndex recibe la mayor nota en recuperación por su orientación a índices y consultas.
Es una valoración de diseño. Solo se ejecutaron las dos primeras opciones.

Recomendación de proyecto final → {ganador} ({puntos:.2f}/5).
"""
    (docs / "matriz_decision.md").write_text(matriz, encoding="utf8")
    (docs / "adr/ADR-010.md").write_text(f"""# ADR-010 · {nombre}

Decisión propuesta el 16/12/2026. {necesidad}

Adoptar {ganador} ({puntos:.2f}/5 en la [matriz](../matriz_decision.md)).
En la [prueba](../comparativa_frameworks.md) se pasa de {antes.count('1')} a {ahora.count('1')} aciertos,
con reglas específicas. La reducción de latencia no demuestra una ventaja del framework.
Mantener las llamadas locales y reservar MCP para clientes externos con autorización en el host.
Asumimos el mantenimiento de estados, reglas y pruebas de transición.
Reabrir la decisión si las paráfrasis degradan el resultado o predomina la búsqueda documental.
""", encoding="utf8")


if __name__ == "__main__":
    for equipo in EQUIPOS:
        evaluar(equipo)
