"""Pruebas del adaptador de evaluación de sesión 7."""

from __future__ import annotations

import json

from comun import llm
from evals import evaluar_rag


def test_evaluador_genera_contexto_citado_desde_la_busqueda(monkeypatch):
    parametros_busqueda = {}

    def buscar_falso(pregunta, k):
        parametros_busqueda["k"] = k
        return [
            {"fuente": "acta.md", "seccion": "Decisiones", "texto": "FARO-142 pasa al sprint 23."}
        ]

    monkeypatch.setattr(
        evaluar_rag,
        "buscar",
        buscar_falso,
    )
    llamadas = {}

    def chat(entrada, **opciones):
        llamadas["entrada"] = entrada
        llamadas["opciones"] = opciones
        return "FARO-142 pasa al sprint 23 [1]."

    monkeypatch.setattr(llm, "chat", chat)
    resultado = evaluar_rag.responder("¿Qué pasa con FARO-142?")

    assert resultado.texto == "FARO-142 pasa al sprint 23 [1]."
    assert resultado.documentos == ["acta.md"]
    assert "[1] acta.md › Decisiones" in llamadas["entrada"]
    assert llamadas["opciones"]["temperatura"] == 0
    assert parametros_busqueda["k"] == 4


def test_conjunto_de_evaluacion_incluye_las_tres_nuevas_preguntas_sin_fuente():
    preguntas = [
        json.loads(line)
        for line in evaluar_rag.RUTA_PREGUNTAS.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    assert len(preguntas) == 23
    sin_fuente = [pregunta for pregunta in preguntas if pregunta["fuente"] is None]
    assert len(sin_fuente) == 5
    nuevas = {pregunta["id"]: pregunta for pregunta in sin_fuente if pregunta["id"] in {"R-21", "R-22", "R-23"}}
    assert set(nuevas) == {"R-21", "R-22", "R-23"}
    assert all(pregunta["tipo"] == "sin_fuente" for pregunta in nuevas.values())
    assert all(pregunta["respuesta"] is None for pregunta in sin_fuente)
