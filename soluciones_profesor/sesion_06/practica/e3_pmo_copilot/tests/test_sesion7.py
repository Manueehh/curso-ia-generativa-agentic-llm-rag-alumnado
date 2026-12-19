"""Pruebas de las mejoras del punto 10 del informe (pendiente para la sesión 7).

Usan el LLM falso del conftest del curso; donde importa la respuesta del modelo se sustituye
``llm.chat`` con ``monkeypatch``. Cubren las piezas comunes (``nucleo`` y ``generacion``) y el
troceado por párrafos de las actas de PMO Copilot.
"""

import pytest

from comun import llm
from comun.documentos import Trozo
from e3_pmo_copilot.rag import busqueda  # pone la carpeta de la práctica en sys.path
from e3_pmo_copilot.rag.corpus import cargar_corpus

import generacion
import nucleo

ACTA_10 = "2026-11-10_seguimiento_faro2.md"
ACTA_24 = "2026-11-24_seguimiento_faro2.md"
ACTA_03 = "2026-11-03_seguimiento_faro2.md"


def _trozos(documento: str, **opciones) -> list[Trozo]:
    return [t for t in cargar_corpus(prefijo_con_codigo=True, **opciones) if t.documento == documento]


# ---------------------------------------------------------------- 10.1 troceado por párrafos
def test_las_actas_sin_encabezados_se_trocean_por_parrafos():
    antes, despues = _trozos(ACTA_10), _trozos(ACTA_10, max_sin_encabezados=400)
    assert len(antes) == 1 and len(despues) >= 4
    seguridad = [t for t in despues if "matrícula" in t.texto]
    assert len(seguridad) == 1 and "telemetría" not in seguridad[0].texto   # un tema por trozo
    assert all(t.texto.startswith("Acta de seguimiento · Proyecto Faro 2.0 (acta del 10/11/2026) — ") for t in despues)


def test_las_actas_con_encabezados_no_cambian():
    assert [t.texto for t in _trozos(ACTA_03)] == [t.texto for t in _trozos(ACTA_03, max_sin_encabezados=400)]


def test_la_minimizacion_se_mantiene_al_trocear_por_parrafos():
    trozos = _trozos(ACTA_24, max_sin_encabezados=400)
    texto = " ".join(t.texto for t in trozos)
    assert "intervención" not in texto and "ausente del 9 al 20 de diciembre" in texto
    assert all(t.metadatos["clasificacion"] == "Confidencial" for t in trozos)


# ---------------------------------------------------------------- 10.2 trozos y documentos
def _trozo(id_: str, documento: str) -> Trozo:
    return Trozo(id_, documento, "Sección", f"texto de {id_}", {})


def test_deduplicar_conserva_el_orden_y_limita_por_documento():
    ranking = [(_trozo("a#0", "a.md"), 0.9), (_trozo("a#1", "a.md"), 0.8), (_trozo("b#0", "b.md"), 0.7),
               (_trozo("a#2", "a.md"), 0.6), (_trozo("c#0", "c.md"), 0.5)]
    assert [t.id for t, _ in nucleo.deduplicar(ranking)] == ["a#0", "b#0", "c#0"]
    assert [t.id for t, _ in nucleo.deduplicar(ranking, 2)] == ["a#0", "a#1", "b#0", "c#0"]


def test_evaluar_distingue_hit3_por_documento_y_por_trozo():
    ranking = [(_trozo("a#0", "a.md"), 0.9), (_trozo("a#1", "a.md"), 0.8), (_trozo("a#2", "a.md"), 0.7),
               (_trozo("b#0", "b.md"), 0.6)]
    r = nucleo.evaluar(lambda consulta, k: ranking, [{"id": "P1", "pregunta": "?", "fuente": "b.md"}])
    assert r["hit@3"] == 1.0 and r["hit@3_trozo"] == 0.0


def test_chroma_con_max_por_documento_no_repite_documentos(tmp_path):
    resultados = busqueda.buscar("riesgos del proyecto", k=8, max_por_documento=1, ruta=tmp_path)
    documentos = [r["documento"] for r in resultados]
    assert len(resultados) == 8 and len(set(documentos)) == len(documentos)


# ---------------------------------------------------------------- 10.4 reordenación selectiva
class _Fijo:
    def __init__(self, documentos: list[str]) -> None:
        self.ranking = [(_trozo(f"{d}#0", d), 1.0) for d in documentos]

    def buscar(self, consulta: str, k: int = 5):
        return self.ranking[:k]


class _Hibrido(_Fijo):
    def __init__(self, lexico: list[str], semantico: list[str]) -> None:
        super().__init__(["hibrido.md"])
        self.lexico, self.semantico = _Fijo(lexico), _Fijo(semantico)


def test_la_reordenacion_selectiva_solo_llama_al_llm_si_las_senales_discrepan():
    reordenador = _Fijo(["reordenado.md"])
    de_acuerdo = nucleo.ReordenadorSelectivo(_Hibrido(["a.md"], ["a.md"]), reordenador)
    en_desacuerdo = nucleo.ReordenadorSelectivo(_Hibrido(["a.md"], ["b.md"]), reordenador)
    assert de_acuerdo.buscar("?", 1)[0][0].documento == "hibrido.md" and de_acuerdo.reordenadas == 0
    assert en_desacuerdo.buscar("?", 1)[0][0].documento == "reordenado.md" and en_desacuerdo.reordenadas == 1


# ---------------------------------------------------------------- 10.3 abstención en la generación
requiere_s07 = pytest.mark.skipif(not generacion.S07_COMPLETO,
                                  reason="Completa el ejercicio 2 de la sesión 7 (s07_ej2_evaluar_rag.py)")

FRAGMENTOS = [{"documento": ACTA_24, "referencia": f"{ACTA_24} › Introducción", "texto": "FARO-142 pasa al sprint 23."}]


@requiere_s07
def test_una_respuesta_sin_citas_se_sustituye_por_la_abstencion():
    documentos = [ACTA_24]
    assert generacion.comprobar_citas("Pasa al sprint 23 [1].", documentos) == "Pasa al sprint 23 [1]."
    assert generacion.comprobar_citas("No consta en la documentación.", documentos) == "No consta en la documentación."
    descartada = generacion.comprobar_citas("El presupuesto es de 250.000 €.", documentos)
    assert generacion.s07.se_abstiene(descartada)
    assert generacion.s07.se_abstiene(generacion.comprobar_citas("Según [7], 250.000 €.", documentos))  # cita fuera de rango


@requiere_s07
def test_responder_sin_fragmentos_se_abstiene_sin_llamar_al_modelo(monkeypatch):
    def no_llamar(*args, **kwargs):
        raise AssertionError("no debería llamar al modelo")

    monkeypatch.setattr(llm, "chat", no_llamar)
    assert generacion.s07.se_abstiene(generacion.responder("¿Presupuesto?", []).texto)


@requiere_s07
def test_responder_en_texto_pasa_los_fragmentos_numerados_y_comprueba_las_citas(monkeypatch):
    llamadas = []
    monkeypatch.setattr(llm, "chat", lambda entrada, **o: llamadas.append((entrada, o)) or "Unos 250.000 €.")
    resultado = generacion.responder("¿Presupuesto?", FRAGMENTOS, modo="texto")
    entrada, opciones = llamadas[0]
    assert entrada.startswith(f"[1] {ACTA_24} › Introducción\n") and "Pregunta: ¿Presupuesto?" in entrada
    assert "No consta en la documentación" in opciones["sistema"] and opciones["temperatura"] == 0
    assert generacion.s07.se_abstiene(resultado.texto) and resultado.documentos == [ACTA_24]
    assert generacion.responder("¿Presupuesto?", FRAGMENTOS, exigir_citas=False, modo="texto").texto == "Unos 250.000 €."


def _responde_json(monkeypatch, texto: str) -> None:
    monkeypatch.setattr(llm, "chat", lambda entrada, **o: texto)


@requiere_s07
def test_en_modo_estructurado_el_codigo_escribe_las_citas(monkeypatch):
    _responde_json(monkeypatch, '{"consta": true, "respuesta": "Pasa al sprint 23.", "fragmentos": [1, 1]}')
    resultado = generacion.responder("¿Por qué FARO-142 pasa al sprint 23?", FRAGMENTOS)
    assert resultado.texto == "Pasa al sprint 23. [1]"
    assert generacion.s07.documentos_citados(resultado.texto, resultado.documentos) == {ACTA_24}


@requiere_s07
def test_en_modo_estructurado_consta_false_o_sin_fragmentos_se_abstiene(monkeypatch):
    _responde_json(monkeypatch, '{"consta": false, "respuesta": "", "fragmentos": []}')
    assert generacion.responder("¿Presupuesto?", FRAGMENTOS).texto == generacion.ABSTENCION
    _responde_json(monkeypatch, '{"consta": true, "respuesta": "250.000 €", "fragmentos": [9]}')   # cita inventada
    assert generacion.s07.se_abstiene(generacion.responder("¿Presupuesto?", FRAGMENTOS).texto)
    _responde_json(monkeypatch, "no es JSON")                                                       # tras reintentos
    assert generacion.responder("¿Presupuesto?", FRAGMENTOS).texto == generacion.ABSTENCION
