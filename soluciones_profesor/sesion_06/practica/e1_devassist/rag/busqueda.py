"""R1 · DevAssist: búsqueda persistente en Chroma con la configuración ganadora (práctica 6, reto 2).

    python -m e1_devassist.rag.busqueda "¿Qué reglas de ruff exige ATL-DES-004?"   (desde la carpeta practica)

La justificación de la configuración está en ``docs/comparativa_busqueda.md``.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from nucleo import RUTA_CHROMA, IndiceChroma, combinar, como_diccionarios, llm  # noqa: E402

from e1_devassist.rag.corpus import DOCUMENTOS_RETO, cargar_corpus  # noqa: E402

# Configuración ganadora (ver docs/comparativa_busqueda.md).
ESTRATEGIA = {"estrategia": "semantica", "candidatos": 20}
CORPUS = {"max_caracteres": 1500, "prefijo_con_codigo": True}
# Trozos de un mismo documento que pueden llegar al contexto (punto 10.2 del informe; None = sin límite).
MAX_POR_DOCUMENTO: int | None = None

# Filtros con nombre: lo que el asistente puede pedir sin conocer la sintaxis de Chroma.
FILTROS: dict[str, dict] = {
    "desarrollo": {"documento": {"$in": DOCUMENTOS_RETO}},
    "guia_estilo": {"documento": "04_guia_estilo_python.md"},
    "arquitectura": {"documento": "05_arquitectura_referencia.md"},
    "normas": {"tipo": {"$in": ["guia", "arquitectura", "politica"]}},
}

_INDICES: dict[tuple[str, bool], IndiceChroma] = {}


def indice(ruta: Path | str | None = None) -> IndiceChroma:
    """Colección persistente, sincronizada con el corpus la primera vez que se usa en el proceso."""
    ruta = Path(ruta or os.getenv("CHROMA_RUTA", RUTA_CHROMA))
    clave = (str(ruta), llm.es_falso())
    if clave not in _INDICES:
        nuevo = IndiceChroma("e1-devassist", ruta, **ESTRATEGIA)
        nuevo.sincronizar(cargar_corpus(**CORPUS))
        _INDICES[clave] = nuevo
    return _INDICES[clave]


def buscar(pregunta: str, k: int = 3, filtro: str | None = None, documento: str | None = None,
           ruta: Path | str | None = None,
           max_por_documento: int | None = MAX_POR_DOCUMENTO) -> list[dict]:
    """Los ``k`` trozos más relevantes como diccionarios (``documento``, ``seccion``, ``puntuacion``, ``texto``…).

    ``filtro`` es uno de ``FILTROS``; ``documento`` restringe a un fichero. Se aplican antes de recuperar.
    """
    if filtro and filtro not in FILTROS:
        raise ValueError(f"Filtro desconocido: {filtro}. Disponibles: {', '.join(FILTROS)}")
    where = combinar(FILTROS.get(filtro or ""), {"documento": documento} if documento else None)
    return como_diccionarios(indice(ruta).buscar(pregunta, k, where, max_por_documento))


if __name__ == "__main__":
    for r in buscar(" ".join(sys.argv[1:]) or "¿Qué reglas de ruff exige ATL-DES-004?"):
        print(f"{r['puntuacion']:.4f}  {r['referencia']}")
