"""Pruebas deterministas del pipeline incremental de ingesta."""

from __future__ import annotations

import json
from pathlib import Path

from comun.documentos import Documento, Trozo
from rag import ingesta
from rag.ingesta import PipelineIngesta, clasificar_cambios, huella


def _trozos(documentos: list[Documento]) -> list[Trozo]:
    trozos = []
    for documento in documentos:
        for posicion, texto in enumerate(documento.texto.split("|")):
            trozos.append(
                Trozo(
                    id=f"{Path(documento.nombre).stem}#{posicion}",
                    documento=documento.nombre,
                    seccion=f"Sección {posicion + 1}",
                    texto=f"{documento.titulo}\n\n{texto}",
                    metadatos=documento.metadatos,
                )
            )
    return trozos


def test_clasificar_cambios():
    documentos = [
        Documento("a.md", "A", "sin cambios"),
        Documento("b.md", "B", "modificado"),
        Documento("d.md", "D", "nuevo"),
    ]
    anterior = {"a.md": huella(documentos[0]), "b.md": huella(Documento("b.md", "B", "antes")), "c.md": "borrado"}
    assert clasificar_cambios(documentos, anterior) == {
        "nuevos": ["d.md"],
        "modificados": ["b.md"],
        "eliminados": ["c.md"],
        "sin_cambios": ["a.md"],
    }


def test_ingesta_incremental_y_cambio_de_configuracion(tmp_path, monkeypatch):
    documentos = [
        Documento("a.md", "A", "uno|dos", {"tipo": "acta", "fecha": "2026-11-03"}),
        Documento("b.md", "B", "tres", {"tipo": "acta", "fecha": "2026-11-10"}),
    ]
    pipeline = PipelineIngesta(tmp_path)

    primera = pipeline.procesar(documentos, _trozos(documentos))
    assert primera == {
        "nuevos": 2,
        "modificados": 0,
        "eliminados": 0,
        "sin_cambios": 0,
        "trozos_indexados": 3,
        "total": 3,
    }
    assert pipeline.procesar(documentos, _trozos(documentos))["trozos_indexados"] == 0

    pipeline.borrar_documento("b.md")
    reparada = pipeline.procesar(documentos, _trozos(documentos))
    assert reparada["modificados"] == 1
    assert reparada["trozos_indexados"] == 1
    assert reparada["total"] == 3

    documentos = [
        Documento("a.md", "A", "solo", {"tipo": "acta", "fecha": "2026-11-03"}),
        Documento("c.md", "C", "nuevo|otro", {"tipo": "informe", "fecha": "2026-11-24"}),
    ]
    tercera = pipeline.procesar(documentos, _trozos(documentos))
    assert tercera == {
        "nuevos": 1,
        "modificados": 1,
        "eliminados": 1,
        "sin_cambios": 0,
        "trozos_indexados": 3,
        "total": 3,
    }
    assert set(pipeline.coleccion.get()["ids"]) == {"a#0", "c#0", "c#1"}
    manifiesto = json.loads(pipeline.ruta_manifiesto.read_text(encoding="utf-8"))
    assert set(manifiesto["documentos"]) == {"a.md", "c.md"}

    monkeypatch.setattr("rag.ingesta.VERSION_ESTRATEGIA", "nueva-configuracion")
    reindexada = pipeline.procesar(documentos, _trozos(documentos))
    assert reindexada["modificados"] == 2
    assert reindexada["trozos_indexados"] == 3


def test_una_llamada_de_embeddings_por_documento(tmp_path, monkeypatch):
    documentos = [
        Documento("a.md", "A", "uno|dos"),
        Documento("b.md", "B", "tres"),
    ]
    llamadas = []
    embeddings_originales = ingesta.llm.embeddings

    def embeddings_contados(textos):
        llamadas.append(textos)
        return embeddings_originales(textos)

    monkeypatch.setattr(ingesta.llm, "embeddings", embeddings_contados)
    PipelineIngesta(tmp_path).procesar(documentos, _trozos(documentos))

    assert [len(llamada) for llamada in llamadas] == [2, 1]
