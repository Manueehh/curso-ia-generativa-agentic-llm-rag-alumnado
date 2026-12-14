"""Pruebas de la búsqueda de DevAssist.

Las de lógica usan el LLM falso (lo activa el conftest del curso) y un Chroma temporal. La prueba de
humo con el modelo real solo se ejecuta con ``CURSO_LLM_REAL=1``:

    CURSO_LLM_REAL=1 pytest soluciones_profesor/sesion_06/practica/e1_devassist -v
"""

import pytest

from e1_devassist.rag import busqueda
from e1_devassist.rag.corpus import DOCUMENTOS_RETO


def test_devuelve_k_resultados_con_referencia(tmp_path):
    resultados = busqueda.buscar("longitud de línea black", k=3, ruta=tmp_path)
    assert len(resultados) == 3
    assert all({"documento", "seccion", "puntuacion", "texto"} <= r.keys() for r in resultados)


def test_filtro_desarrollo_solo_devuelve_documentos_del_reto(tmp_path):
    resultados = busqueda.buscar("¿Cuántos días de vacaciones tengo?", k=10, filtro="desarrollo", ruta=tmp_path)
    assert resultados and {r["documento"] for r in resultados} <= set(DOCUMENTOS_RETO)


def test_filtro_por_documento(tmp_path):
    resultados = busqueda.buscar("pruebas", k=5, documento="04_guia_estilo_python.md", ruta=tmp_path)
    assert {r["documento"] for r in resultados} == {"04_guia_estilo_python.md"}


def test_el_codigo_del_documento_esta_en_el_texto_indexado(tmp_path):
    resultados = busqueda.buscar("ruff", k=20, documento="04_guia_estilo_python.md", ruta=tmp_path)
    assert resultados and all(r["texto"].startswith("Guía de estilo de Python (ATL-DES-004) — ") for r in resultados)


def test_filtro_desconocido_falla(tmp_path):
    with pytest.raises(ValueError):
        busqueda.buscar("x", filtro="inventado", ruta=tmp_path)


def test_la_segunda_sincronizacion_no_reindexa(tmp_path):
    indice = busqueda.indice(tmp_path)
    assert indice.sincronizar(busqueda.cargar_corpus(**busqueda.CORPUS)) is False


@pytest.mark.llm_real
@pytest.mark.parametrize("pregunta, fuente", [
    ("¿Qué reglas de ruff exige ATL-DES-004?", "04_guia_estilo_python.md"),
    ("¿Mi servicio puede conectarse directamente a la API de un proveedor de modelos de lenguaje?",
     "05_arquitectura_referencia.md"),
    ("Se me ha colado un token en un commit, ¿qué hago?", "02_politica_seguridad_informacion.md"),
])
def test_humo_recupera_la_fuente_en_top3(pregunta, fuente):
    assert fuente in [r["documento"] for r in busqueda.buscar(pregunta, k=3)]
