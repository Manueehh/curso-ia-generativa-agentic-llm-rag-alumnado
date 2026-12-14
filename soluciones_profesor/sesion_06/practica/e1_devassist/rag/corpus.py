"""R1 · DevAssist: documentos indexables.

Se indexan los 12 documentos generales: el asistente debe saber decir «eso no está en la guía» y las
preguntas de desarrollo a veces caen en la política de seguridad o en la de IA. El código de
``datos/atlantica/codigo`` NO se indexa (ADR-002: se lee con la herramienta de repositorio).
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from nucleo import Trozo, corpus_general  # noqa: E402

# Documentos propios del reto, para el filtro ``ambito="desarrollo"``.
DOCUMENTOS_RETO = [
    "02_politica_seguridad_informacion.md",
    "03_politica_uso_ia.md",
    "04_guia_estilo_python.md",
    "05_arquitectura_referencia.md",
    "08_procedimiento_gestion_cambios.md",
]


def cargar_corpus(max_caracteres: int = 1500, prefijo_con_codigo: bool = False) -> list[Trozo]:
    """``prefijo_con_codigo`` añade el código del documento (``ATL-…``) a la cabecera de cada trozo."""
    return corpus_general(max_caracteres, prefijo_con_codigo)
