"""Hace importables los módulos del proyecto y del curso en las pruebas y activa el LLM falso.

Las pruebas marcadas con ``@pytest.mark.llm_real`` usan el modelo configurado en el ``.env`` y solo se
ejecutan con ``CURSO_LLM_REAL=1`` (misma convención que el ``conftest.py`` del curso). Sin esa variable se
saltan, así que ``pytest tests`` es siempre determinista.
"""

import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
import entorno  # noqa: E402,F401


def pytest_configure(config):
    config.addinivalue_line("markers", "llm_real: prueba con el modelo real (requiere CURSO_LLM_REAL=1)")


def pytest_collection_modifyitems(config, items):
    if os.getenv("CURSO_LLM_REAL") == "1":
        return
    saltar = pytest.mark.skip(reason="usa el modelo real: ejecútala con CURSO_LLM_REAL=1")
    for item in items:
        if "llm_real" in item.keywords:
            item.add_marker(saltar)


@pytest.fixture(autouse=True)
def _llm_falso(request):
    from comun import llm

    if "llm_real" in request.keywords:
        llm.usar_llm_real()
        yield
        return
    llm.usar_llm_falso()
    yield
    llm.usar_llm_real()
