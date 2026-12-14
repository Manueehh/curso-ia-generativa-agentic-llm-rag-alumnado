"""Evalúa recuperación, citas, cobertura y abstención del RAG de PMO Copilot.

    python -m evals.evaluar_rag                  # genera las respuestas con el modelo y las evalúa
    python -m evals.evaluar_rag --reverificar    # solo aplica la verificación de citas a las guardadas
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import entorno  # noqa: F401  (configura sys.path)
from comun import llm
from agente.verificacion import verificar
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


def _fragmentos(resultados: list[dict]) -> dict[int, list[str]]:
    return {numero: [f"{r['fuente']} › {r['seccion']}\n{r['texto']}"] for numero, r in enumerate(resultados, start=1)}


def _verificacion(pregunta: str, texto: str, resultados: list[dict]) -> dict[str, object]:
    """ADR-003: ¿las cifras de la respuesta están en los fragmentos que cita?"""
    comprobacion = verificar(texto, _fragmentos(resultados), pregunta)
    return {"verificada": comprobacion.verificada, "motivo": comprobacion.motivo,
            "cifras_sin_respaldo": comprobacion.cifras_sin_respaldo}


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
    RESPUESTAS.append({"pregunta": pregunta, "texto": texto, "documentos": documentos,
                       "verificacion": _verificacion(pregunta, texto, resultados)})
    return Resultado(texto, documentos)


def resumen_verificacion(preguntas: list[dict], respuestas: list[dict]) -> dict[str, object]:
    """Cuántas respuestas marcaría la verificación, separando las preguntas con y sin fuente."""
    sin_fuente = {p["pregunta"] for p in preguntas if not p.get("fuente")}
    marcadas = [r for r in respuestas if r["verificacion"]["verificada"] is False]
    return {
        "marcadas_sin_verificar": len(marcadas),
        "marcadas_en_preguntas_sin_fuente": sum(r["pregunta"] in sin_fuente for r in marcadas),
        "marcadas_en_preguntas_con_fuente": sum(r["pregunta"] not in sin_fuente for r in marcadas),
        "detalle": [{"pregunta": r["pregunta"], **r["verificacion"]} for r in marcadas],
    }


def reverificar() -> None:
    """Aplica la verificación a las respuestas ya guardadas, sin volver a llamar al modelo de chat.

    Se recuperan otra vez los fragmentos de cada pregunta. Entre máquinas, los embeddings pueden variar
    lo justo para intercambiar dos posiciones: si salen los mismos documentos, se reordenan para respetar
    la numeración [n] que vio el modelo; si salen otros, la pregunta no se puede verificar y se avisa.
    """
    datos = json.loads(RUTA_RESULTADOS.read_text(encoding="utf-8"))
    preguntas = [json.loads(l) for l in RUTA_PREGUNTAS.read_text(encoding="utf-8").splitlines() if l.strip()]
    for respuesta in datos["respuestas"]:
        resultados = buscar(respuesta["pregunta"], k=datos["k"])
        if sorted(r["fuente"] for r in resultados) != sorted(respuesta["documentos"]):
            print(f"AVISO: la recuperación ha cambiado, no se verifica: {respuesta['pregunta']}")
            respuesta["verificacion"] = {"verificada": None, "motivo": "recuperación distinta", "cifras_sin_respaldo": []}
            continue
        # Mismos documentos (puede haber varios trozos de uno): se emparejan en el orden guardado.
        pendientes = list(resultados)
        resultados = [pendientes.pop(next(i for i, r in enumerate(pendientes) if r["fuente"] == f))
                      for f in respuesta["documentos"]]
        respuesta["verificacion"] = _verificacion(respuesta["pregunta"], respuesta["texto"], resultados)
    datos["verificacion"] = resumen_verificacion(preguntas, datos["respuestas"])
    RUTA_RESULTADOS.write_text(json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in datos["verificacion"].items() if k != "detalle"}, ensure_ascii=False))
    for fila in datos["verificacion"]["detalle"]:
        print(f"- {fila['pregunta']}\n  {fila['motivo']}")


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
        "verificacion": resumen_verificacion(preguntas, RESPUESTAS),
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
    reverificar() if "--reverificar" in sys.argv else main()
