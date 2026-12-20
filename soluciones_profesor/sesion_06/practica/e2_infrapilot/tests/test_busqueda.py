"""Pruebas de la búsqueda de InfraPilot.

Las de lógica usan el LLM falso (lo activa el conftest del curso) y un Chroma temporal. La prueba de
humo con el modelo real solo se ejecuta con ``CURSO_LLM_REAL=1``:

    CURSO_LLM_REAL=1 pytest soluciones_profesor/sesion_06/practica/e2_infrapilot -v
"""

import pytest

from e2_infrapilot.rag import busqueda
from e2_infrapilot.rag.corpus import CATALOGO, POLITICA


def test_devuelve_k_resultados(tmp_path):
    assert len(busqueda.buscar("tipos de instancia permitidos", k=3, ruta=tmp_path)) == 3


def test_filtro_plataforma_solo_politica_y_catalogo(tmp_path):
    resultados = busqueda.buscar("¿Cuántos días de vacaciones tengo?", k=20, filtro="plataforma", ruta=tmp_path)
    assert resultados and {r["documento"] for r in resultados} <= {POLITICA, CATALOGO}


def test_filtro_catalogo(tmp_path):
    resultados = busqueda.buscar("coste", k=5, filtro="catalogo", ruta=tmp_path)
    assert {r["documento"] for r in resultados} == {CATALOGO}


def test_filtro_combinado_con_documento_vacio_si_no_coinciden(tmp_path):
    assert busqueda.buscar("coste", k=5, filtro="catalogo", documento=POLITICA, ruta=tmp_path) == []


def test_identificador_tecnico_exacto(tmp_path):
    # Con el LLM falso la rama semántica es ruido: la rama BM25 de la híbrida debe bastar para el top 3.
    resultados = busqueda.buscar("cluster_k8s", k=3, filtro="catalogo", ruta=tmp_path)
    assert any("cluster_k8s" in r["seccion"] for r in resultados)


def test_la_segunda_sincronizacion_no_reindexa(tmp_path):
    indice = busqueda.indice(tmp_path)
    assert indice.sincronizar(busqueda.cargar_corpus(**busqueda.CORPUS)) is False


@pytest.mark.llm_real
@pytest.mark.parametrize("pregunta, fuente", [
    ("¿Puedo levantar una máquina con tarjeta gráfica para entrenar modelos?", POLITICA),
    ("¿Cuántos nodos admite cluster_k8s?", CATALOGO),
    ("¿El asistente de IA puede desplegar él mismo lo que propone?", "08_procedimiento_gestion_cambios.md"),
])
def test_humo_recupera_la_fuente_en_top3(pregunta, fuente):
    assert fuente in [r["documento"] for r in busqueda.buscar(pregunta, k=3)]
