"""R3 · PMO Copilot: búsqueda persistente en Chroma con la configuración ganadora (práctica 6, reto 2).

    python -m e3_pmo_copilot.rag.busqueda "¿Por qué FARO-142 pasa al sprint 23?"   (desde la carpeta practica)

La justificación de la configuración está en ``docs/comparativa_busqueda.md``.

Permisos (ADR-003): lo clasificado como ``Restringido`` se excluye **en la consulta a Chroma**, antes
de recuperar, salvo que quien llama declare ``autorizado_restringido=True`` (lista nominal de
Seguridad). Denegar por defecto.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from nucleo import RUTA_CHROMA, IndiceChroma, combinar, como_diccionarios, llm  # noqa: E402

from e3_pmo_copilot.rag.corpus import METODOLOGIA, cargar_corpus  # noqa: E402

# Configuración ganadora (ver docs/comparativa_busqueda.md).
ESTRATEGIA = {"estrategia": "hibrida", "candidatos": 20, "k_rrf": 60}
CORPUS = {"max_caracteres": 1500, "prefijo_con_codigo": True}
# Trozos de un mismo documento que pueden llegar al contexto (punto 10.2 del informe; None = sin límite).
MAX_POR_DOCUMENTO: int | None = 1

FILTROS: dict[str, dict] = {
    "proyecto": {"proyecto": "faro2"},               # actas + informe de Faro 2.0
    "actas": {"tipo": "acta"},
    "informes": {"tipo": "informe"},
    "metodologia": {"documento": METODOLOGIA},
    "pmo": {"$or": [{"proyecto": "faro2"}, {"documento": METODOLOGIA}]},
}
SIN_RESTRINGIDO = {"clasificacion": {"$ne": "Restringido"}}

_INDICES: dict[tuple[str, bool], IndiceChroma] = {}


def indice(ruta: Path | str | None = None) -> IndiceChroma:
    """Colección persistente, sincronizada con el corpus la primera vez que se usa en el proceso."""
    ruta = Path(ruta or os.getenv("CHROMA_RUTA", RUTA_CHROMA))
    clave = (str(ruta), llm.es_falso())
    if clave not in _INDICES:
        nuevo = IndiceChroma("e3-pmo-copilot", ruta, **ESTRATEGIA)
        nuevo.sincronizar(cargar_corpus(**CORPUS))
        _INDICES[clave] = nuevo
    return _INDICES[clave]


def buscar(pregunta: str, k: int = 3, filtro: str | None = None, desde: int | None = None,
           hasta: int | None = None, autorizado_restringido: bool = False,
           ruta: Path | str | None = None,
           max_por_documento: int | None = MAX_POR_DOCUMENTO) -> list[dict]:
    """Los ``k`` trozos más relevantes como diccionarios.

    * ``filtro``: uno de ``FILTROS``.
    * ``desde`` / ``hasta``: fechas ``AAAAMMDD`` (incluidas) de actas e informes; deja fuera los
      documentos sin fecha.
    * ``autorizado_restringido``: solo para personas de la lista nominal de Seguridad.
    """
    if filtro and filtro not in FILTROS:
        raise ValueError(f"Filtro desconocido: {filtro}. Disponibles: {', '.join(FILTROS)}")
    where = combinar(
        None if autorizado_restringido else SIN_RESTRINGIDO,
        FILTROS.get(filtro or ""),
        {"fecha": {"$gte": desde}} if desde else None,
        {"fecha": {"$lte": hasta}} if hasta else None,
    )
    return como_diccionarios(indice(ruta).buscar(pregunta, k, where, max_por_documento))


if __name__ == "__main__":
    for r in buscar(" ".join(sys.argv[1:]) or "¿Por qué FARO-142 pasa al sprint 23?"):
        print(f"{r['puntuacion']:.4f}  {r['referencia']}")
