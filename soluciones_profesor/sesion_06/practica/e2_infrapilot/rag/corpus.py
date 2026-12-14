"""R2 · InfraPilot: documentos indexables.

Se indexan los 12 documentos generales. El catálogo también se indexa por secciones (un módulo por
sección) para poder citarlo, aunque ADR-002 lo pase además completo como contexto fijo y los costes
se calculen con la herramienta, nunca con el texto recuperado.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from nucleo import Trozo, corpus_general  # noqa: E402

POLITICA = "06_politica_infraestructura_cloud.md"
CATALOGO = "07_catalogo_modulos_terraform.md"
CAMBIOS = "08_procedimiento_gestion_cambios.md"
DOCUMENTOS_RETO = [POLITICA, CATALOGO, CAMBIOS]


def cargar_corpus(max_caracteres: int = 1500, prefijo_con_codigo: bool = False) -> list[Trozo]:
    """``prefijo_con_codigo`` añade el código del documento (``ATL-…``) a la cabecera de cada trozo."""
    return corpus_general(max_caracteres, prefijo_con_codigo)
