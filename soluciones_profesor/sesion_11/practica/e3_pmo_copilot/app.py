"""Interfaz de PMO Copilot.

    python -m streamlit run soluciones_profesor/sesion_11/practica/e3_pmo_copilot/app.py
"""

import importlib
import sys
from pathlib import Path

CARPETA = Path(__file__).resolve().parent
RAIZ = CARPETA.parents[3]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))
paquete = ".".join(CARPETA.relative_to(RAIZ).parts)
interfaz = importlib.import_module(f"{paquete.rpartition('.')[0]}.interfaz")
asistente = importlib.import_module(f"{paquete}.asistente")

interfaz.ejecutar("PMO Copilot", "📋", lambda: asistente.crear_asistente())
