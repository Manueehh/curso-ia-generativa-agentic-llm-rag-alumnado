import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ingesta_incremental import IndiceIncremental
from comun import llm
from comun.documentos import Trozo


def test_solo_recalcula_documentos_modificados_y_reanuda_desde_chroma(tmp_path, monkeypatch):
    a = Trozo("a#0", "a.md", "Inicio", "Texto de A", {"clasificacion": "Interno", "fecha": 20261211})
    a_extra = Trozo("a#1", "a.md", "Anexo", "Texto del anexo", {})
    b = Trozo("b#0", "b.md", "Inicio", "Texto de B", {})
    c = Trozo("c#0", "c.md", "Inicio", "Texto de C", {})
    indice = IndiceIncremental("prueba", tmp_path)
    assert indice.sincronizar([a, a_extra, b, c])["trozos_indexados"] == 4
    indice.buscar("Texto del anexo")

    llamadas = []
    embeddings = llm.embeddings

    def registrar(textos, **opciones):
        llamadas.append(textos)
        return embeddings(textos, **opciones)

    monkeypatch.setattr(llm, "embeddings", registrar)
    a.metadatos["clasificacion"] = "Restringido"
    del a.metadatos["fecha"]
    assert indice.sincronizar([a, b]) == {
        "nuevos": 0, "modificados": 1, "eliminados": 1, "sin_cambios": 1,
        "trozos_indexados": 1, "total": 2,
    }
    assert llamadas == [[a.texto]]
    assert "fecha" not in indice.coleccion.get(ids=[a.id], include=["metadatas"])["metadatas"][0]
    visibles = indice.buscar("Texto de A", where={"clasificacion": {"$ne": "Restringido"}})
    assert [trozo.id for trozo, _ in visibles] == [b.id]

    reabierto = IndiceIncremental("prueba", tmp_path)
    llamadas.clear()
    assert reabierto.sincronizar([b, a])["sin_cambios"] == 2
    assert llamadas == []
