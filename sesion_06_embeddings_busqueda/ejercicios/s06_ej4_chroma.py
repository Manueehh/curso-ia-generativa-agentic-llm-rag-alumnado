"""Sesión 6 - Ejercicio 4: base vectorial persistente con Chroma.

    python sesion_06_embeddings_busqueda/ejercicios/s06_ej4_chroma.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import chromadb

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from comun import llm  # noqa: E402
from comun.documentos import Trozo  # noqa: E402

RUTA = Path(__file__).resolve().parents[2] / "indices" / "chroma"


def crear_coleccion(ruta: Path | str = RUTA, nombre: str = "atlantica"):
    """Cliente persistente en ``ruta`` y colección con distancia coseno, SIN función de embeddings
    propia de Chroma (``embedding_function=None``)."""
    cliente = chromadb.PersistentClient(path=str(ruta))
    return cliente.get_or_create_collection(name=nombre, metadata={"hnsw:space": "cosine"}, embedding_function=None)


def indexar(coleccion, trozos: list[Trozo], lote: int = 64) -> int:
    """Calcula los embeddings con ``llm.embeddings`` y hace ``upsert`` por lotes con:
    ids = ``trozo.id``, documents = ``trozo.texto``, embeddings y metadatas ``{"documento", "seccion"}``
    más los ``trozo.metadatos``. Devuelve el número de elementos de la colección al terminar."""
    for inicio in range(0, len(trozos), lote):
        grupo = trozos[inicio:inicio + lote]
        coleccion.upsert(
            ids=[t.id for t in grupo],
            documents=[t.texto for t in grupo],
            embeddings=llm.embeddings([t.texto for t in grupo]),
            metadatas=[{"documento": t.documento, "seccion": t.seccion, **t.metadatos} for t in grupo],
        )
    return coleccion.count()


def consultar(coleccion, pregunta: str, k: int = 4, documento: str | None = None) -> list[dict]:
    """Consulta con el embedding de la pregunta. Si se indica ``documento``, filtra por ese metadato.

    Devuelve una lista de ``{"id", "documento", "seccion", "similitud", "texto"}`` donde
    ``similitud = 1 - distancia`` redondeada a 4 decimales.
    """
    parametros = {"query_embeddings": llm.embeddings(pregunta), "n_results": k}
    if documento:
        parametros["where"] = {"documento": documento}
    r = coleccion.query(**parametros)
    return [
        {"id": id_, "documento": meta["documento"], "seccion": meta["seccion"],
         "similitud": round(1 - distancia, 4), "texto": texto}
        for id_, meta, distancia, texto in zip(r["ids"][0], r["metadatas"][0], r["distances"][0], r["documents"][0])
    ]


if __name__ == "__main__":
    from comun.documentos import cargar_trozos

    coleccion = crear_coleccion()
    print("Elementos indexados:", indexar(coleccion, cargar_trozos()))
    for r in consultar(coleccion, "¿Qué tipos de instancia están permitidos?", k=3):
        print(r["similitud"], r["documento"], "›", r["seccion"])
    print("\nSolo en el catálogo de módulos:")
    for r in consultar(coleccion, "¿Cuánto cuesta una máquina?", k=2, documento="07_catalogo_modulos_terraform.md"):
        print(r["similitud"], r["seccion"])
