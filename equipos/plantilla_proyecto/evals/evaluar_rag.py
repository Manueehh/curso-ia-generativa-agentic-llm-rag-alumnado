"""Evalúa recuperación, citas, cobertura y abstención del RAG de PMO Copilot.

    python -m evals.evaluar_rag
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import entorno  # noqa: F401  (configura sys.path)
from comun import llm
from rag.busqueda import buscar

CARPETA_EJERCICIOS = entorno.CURSO_RAIZ / "sesion_07_indexacion_agentes" / "ejercicios"
sys.path.insert(0, str(CARPETA_EJERCICIOS))
from s07_ej2_evaluar_rag import Resultado, UMBRALES, checklist, evaluar  # noqa: E402

RUTA_PREGUNTAS = Path(__file__).with_name("preguntas_recuperacion.jsonl")
RUTA_RESULTADOS = Path(__file__).with_name("resultados_rag.json")
K_RESULTADOS = 4
RESPUESTAS: list[dict[str, object]] = []
SISTEMA = (
    "Eres PMO Copilot de Atlántica Logística. Responde usando solo los fragmentos proporcionados "
    "y cita cada dato con [n], el número del fragmento. Si no contienen la respuesta, responde "
    "exactamente «No consta en la documentación». No inventes datos."
)


def responder(pregunta: str) -> Resultado:
    resultados = buscar(pregunta, k=K_RESULTADOS)
    contexto = "\n\n".join(
        f"[{numero}] {resultado['fuente']} › {resultado['seccion']}\n{resultado['texto']}"
        for numero, resultado in enumerate(resultados, start=1)
    )
    texto = llm.chat(
        f"Fragmentos:\n{contexto}\n\nPregunta: {pregunta}",
        sistema=SISTEMA,
        temperatura=0,
    )
    documentos = [resultado["fuente"] for resultado in resultados]
    RESPUESTAS.append({"pregunta": pregunta, "texto": texto, "documentos": documentos})
    return Resultado(texto, documentos)


def main() -> None:
    RESPUESTAS.clear()
    preguntas = [
        json.loads(line)
        for line in RUTA_PREGUNTAS.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    por_pregunta, metricas = evaluar(responder, preguntas)
    filas_checklist = checklist(metricas, UMBRALES)
    datos = {
        "preguntas": len(preguntas),
        "k": K_RESULTADOS,
        "modelo_chat": llm.MODELO_CHAT,
        "modelo_embeddings": llm.MODELO_EMBEDDINGS,
        "metricas": metricas,
        "checklist": filas_checklist,
        "por_pregunta": por_pregunta,
        "respuestas": RESPUESTAS,
    }
    RUTA_RESULTADOS.write_text(
        json.dumps(datos, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    for fila in filas_checklist:
        estado = "OK" if fila["cumple"] else "NO"
        print(f"{estado:2} {fila['criterio']:22} {fila['valor']} (umbral {fila['umbral']})")
    print(f"\n{len(preguntas)} preguntas. Resultados: {RUTA_RESULTADOS}")


if __name__ == "__main__":
    main()
