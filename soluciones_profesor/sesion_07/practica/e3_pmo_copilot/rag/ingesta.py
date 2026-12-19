"""Ingesta del corpus de e3-pmo-copilot con la configuración de la práctica 6."""
from pathlib import Path

from ingesta_incremental import IndiceIncremental, RUTA_INDICES
from e3_pmo_copilot.rag.busqueda import CORPUS, ESTRATEGIA, MAX_POR_DOCUMENTO, SIN_RESTRINGIDO
from e3_pmo_copilot.rag.corpus import cargar_corpus

FILTRO = SIN_RESTRINGIDO


def ingestar(ruta: Path = RUTA_INDICES) -> tuple[IndiceIncremental, dict[str, int]]:
    indice = IndiceIncremental("e3-pmo-copilot", ruta, **ESTRATEGIA)
    return indice, indice.sincronizar(cargar_corpus(**CORPUS))
