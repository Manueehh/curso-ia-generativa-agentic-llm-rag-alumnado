"""Pruebas de rag/busqueda.py (práctica 6).

Las deterministas usan el LLM falso (conftest.py) y un índice Chroma temporal.
La prueba de humo usa el modelo real y solo se ejecuta con:
    PRUEBAS_REALES=1 pytest tests/test_busqueda.py
"""

from __future__ import annotations

import os

import pytest

from comun import llm
from rag.busqueda import Indice, corpus, documento_completo, fecha_en_pregunta, trozos_ganadores


@pytest.fixture(scope="module")
def indice_falso(tmp_path_factory):
    llm.usar_llm_falso()
    return Indice(tmp_path_factory.mktemp("chroma"))


@pytest.mark.parametrize("pregunta, esperado", [
    ("¿Quién asistió a la reunión del 10/11?", "2026-11-10"),
    ("Riesgos de la reunión del 3 de noviembre", "2026-11-03"),
    ("Acta del 24-11-2026", "2026-11-24"),
    ("¿Cuántas semanas dura un sprint?", None),
])
def test_fecha_en_pregunta(pregunta, esperado):
    assert fecha_en_pregunta(pregunta) == esperado


def test_el_corpus_llega_saneado():
    """El dato de salud del acta del 24/11 no se indexa (ATL-SEG-002 §2)."""
    acta = next(d for d in corpus() if d.nombre.startswith("2026-11-24"))
    assert "intervención" not in acta.texto and "no estará disponible del 9 al 20 de diciembre" in acta.texto


def test_el_codigo_del_documento_esta_en_el_texto_del_trozo():
    trozos = [t for t in trozos_ganadores() if t.documento == "09_metodologia_proyectos.md"]
    assert trozos and all("ATL-PMO-009" in t.texto for t in trozos)


def test_documento_completo_devuelve_el_acta_entera_y_saneada():
    texto = documento_completo("2026-11-24_seguimiento_faro2.md")
    assert texto.startswith("Acta de seguimiento de Faro 2.0 del 24 de noviembre de 2026")
    assert "Riesgo nuevo" in texto and "intervención" not in texto


def test_filtro_por_tipo(indice_falso):
    resultados = indice_falso.buscar("riesgos del proyecto", k=5, tipo="acta")
    assert resultados and all(r["tipo"] == "acta" for r in resultados)


def test_filtro_por_fecha_explicito_y_automatico(indice_falso):
    explicito = indice_falso.buscar("riesgos", k=5, fecha="2026-11-03")
    automatico = indice_falso.buscar("¿Qué riesgos hubo en la reunión del 3 de noviembre?", k=5, fecha_automatica=True)
    for resultados in (explicito, automatico):
        assert resultados and {r["fuente"] for r in resultados} == {"2026-11-03_seguimiento_faro2.md"}


def test_fecha_sin_actas_no_filtra(indice_falso):
    """Una fecha sin documentos (25/12) no deja la búsqueda vacía: se busca en todo el corpus."""
    assert indice_falso.buscar("¿Qué pasó el 25/12?", k=3, fecha_automatica=True)


def test_tipo_desconocido_da_error(indice_falso):
    with pytest.raises(ValueError):
        indice_falso.buscar("x", tipo="correo")


@pytest.mark.skipif(os.getenv("PRUEBAS_REALES") != "1", reason="necesita Ollama: PRUEBAS_REALES=1")
@pytest.mark.parametrize("pregunta, fuente", [
    ("¿Qué pasa con FARO-142?", "2026-11-24_seguimiento_faro2.md"),
    ("¿Con qué serie de puntos se estiman las historias de usuario?", "09_metodologia_proyectos.md"),
    ("¿Para qué información se exige AES-256?", "02_politica_seguridad_informacion.md"),
])
def test_humo_modelo_real(pregunta, fuente):
    llm.usar_llm_real()
    resultados = Indice().buscar(pregunta, k=3, fecha_automatica=True)
    assert fuente in [r["fuente"] for r in resultados]
