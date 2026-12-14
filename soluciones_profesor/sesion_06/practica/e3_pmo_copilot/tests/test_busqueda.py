"""Pruebas de la búsqueda de PMO Copilot.

Las de lógica usan el LLM falso (lo activa el conftest del curso) y un Chroma temporal. La prueba de
humo con el modelo real solo se ejecuta con ``CURSO_LLM_REAL=1``:

    CURSO_LLM_REAL=1 pytest soluciones_profesor/sesion_06/practica/e3_pmo_copilot -v
"""

import pytest

from comun import llm
from e3_pmo_copilot.rag import busqueda
from e3_pmo_copilot.rag.corpus import INDICIOS_SALUD, cargar_corpus, minimizar

ACTA_24 = "2026-11-24_seguimiento_faro2.md"


def test_las_actas_se_indexan_con_metadatos():
    actas = [t for t in cargar_corpus() if t.metadatos.get("tipo") == "acta"]
    assert {t.documento for t in actas} >= {ACTA_24, "2026-11-03_seguimiento_faro2.md"}
    assert all(t.metadatos["proyecto"] == "faro2" and t.metadatos["fecha"] >= 20261103 for t in actas)


def test_el_dato_de_salud_del_acta_se_redacta_antes_de_indexar():
    texto = " ".join(t.texto for t in cargar_corpus() if t.documento == ACTA_24)
    assert "intervención" not in texto and "de baja" not in texto
    assert "ausente del 9 al 20 de diciembre" in texto       # lo que el PMO necesita para planificar
    assert minimizar("Ana estará de baja por una intervención programada.") == "Ana estará ausente [motivo personal omitido]."


def test_filtro_actas_y_rango_de_fechas(tmp_path):
    resultados = busqueda.buscar("riesgos", k=10, filtro="actas", desde=20261110, hasta=20261117, ruta=tmp_path)
    assert resultados
    assert {r["documento"] for r in resultados} <= {"2026-11-10_seguimiento_faro2.md", "2026-11-17_seguimiento_faro2.md"}


def test_filtro_pmo_excluye_documentos_de_otros_retos(tmp_path):
    resultados = busqueda.buscar("¿Qué etiquetas lleva un recurso en la nube?", k=10, filtro="pmo", ruta=tmp_path)
    assert all(r["metadatos"].get("proyecto") == "faro2" or r["documento"].startswith("09_") for r in resultados)


def test_lo_restringido_no_se_recupera_sin_autorizacion(tmp_path):
    indice = busqueda.indice(tmp_path)
    texto = "Acta reservada: Ana está de baja médica por enfermedad."
    assert INDICIOS_SALUD.search(texto)
    indice.coleccion.upsert(ids=["reservado#0"], documents=[texto], embeddings=llm.embeddings(texto),
                            metadatas=[{"documento": "reservado.md", "seccion": "Introducción", "tipo": "acta",
                                        "proyecto": "faro2", "fecha": 20261201, "clasificacion": "Restringido"}])
    indice._bm25.clear()
    sin_permiso = busqueda.buscar(texto, k=200, ruta=tmp_path)
    con_permiso = busqueda.buscar(texto, k=200, autorizado_restringido=True, ruta=tmp_path)
    assert "reservado.md" not in [r["documento"] for r in sin_permiso]
    assert con_permiso[0]["documento"] == "reservado.md"


def test_la_segunda_sincronizacion_no_reindexa(tmp_path):
    indice = busqueda.indice(tmp_path)
    assert indice.sincronizar(busqueda.cargar_corpus(**busqueda.CORPUS)) is False


@pytest.mark.llm_real
@pytest.mark.parametrize("pregunta, fuente", [
    ("¿Por qué FARO-142 pasa al sprint 23?", ACTA_24),
    ("¿Qué se decidió el 17/11 sobre el piloto?", "2026-11-17_seguimiento_faro2.md"),
    # E3-R09: su acta es el 3.er documento pero era el 4.º trozo (dos de ATL-SEG-002 delante). Entra
    # en el top 3 desde que la búsqueda deduplica por documento (MAX_POR_DOCUMENTO = 1, punto 10.2).
    ("¿Qué pidió el responsable de seguridad sobre los datos de los conductores en el portal?",
     "2026-11-10_seguimiento_faro2.md"),
    ("¿A partir de qué nivel hay que subir un riesgo a dirección?", "09_metodologia_proyectos.md"),
])
def test_humo_recupera_la_fuente_en_top3(pregunta, fuente):
    assert fuente in [r["documento"] for r in busqueda.buscar(pregunta, k=3)]
