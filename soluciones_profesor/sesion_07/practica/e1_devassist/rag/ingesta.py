"""Ingesta del corpus de e1-devassist con la configuración de la práctica 6."""
from pathlib import Path

from ingesta_incremental import IndiceIncremental, RUTA_INDICES
from e1_devassist.rag.busqueda import CORPUS, ESTRATEGIA, MAX_POR_DOCUMENTO
from e1_devassist.rag.corpus import cargar_corpus

FILTRO = None


def ingestar(ruta: Path = RUTA_INDICES) -> tuple[IndiceIncremental, dict[str, int]]:
    indice = IndiceIncremental("e1-devassist", ruta, **ESTRATEGIA)
    return indice, indice.sincronizar(cargar_corpus(**CORPUS))
