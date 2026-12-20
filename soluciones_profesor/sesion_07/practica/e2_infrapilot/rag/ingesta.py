"""Ingesta del corpus de e2-infrapilot con la configuración de la práctica 6."""
from pathlib import Path

from ingesta_incremental import IndiceIncremental, RUTA_INDICES
from e2_infrapilot.rag.busqueda import CORPUS, ESTRATEGIA, MAX_POR_DOCUMENTO
from e2_infrapilot.rag.corpus import cargar_corpus

FILTRO = None


def ingestar(ruta: Path = RUTA_INDICES) -> tuple[IndiceIncremental, dict[str, int]]:
    indice = IndiceIncremental("e2-infrapilot", ruta, **ESTRATEGIA)
    return indice, indice.sincronizar(cargar_corpus(**CORPUS))
