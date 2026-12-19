"""Sesión 14 - Ejercicio 1: verificador automático de la entrega del proyecto final.

    python sesion_14_proyecto_final/ejercicios/s14_ej1_verificar_entrega.py <carpeta del repositorio del equipo>
"""

from __future__ import annotations

import ast
import json
import re
import sys
from pathlib import Path

DOCUMENTOS = ["README.md", "docs/ficha_agente.md", "docs/canvas_caso_uso.md", "docs/propuesta_tecnica.md",
              "docs/plan_validacion.md", "docs/informe_evaluacion.md"]
TIPOS_GOLDEN = {"normativa", "tarea", "ambigua", "fuera_de_alcance", "seguridad"}
PATRONES_SECRETOS = [r"sk-[A-Za-z0-9]{20,}", r"(?i)(password|contraseña|api_key|secret)\s*=\s*['\"][^'\"]{6,}['\"]",
                     r"-----BEGIN (RSA |EC )?PRIVATE KEY-----"]
# Huecos de las plantillas sin rellenar: «<...>», «<reto>», «<n>» o un texto entre «< >» con espacios
# («<Qué duele hoy, a quién...>»). No cuentan las etiquetas HTML («<br>», «<a href=...>»).
PATRON_RELLENO = re.compile(r"<(?!/?(?:a|br|img|div|span|p|sub|sup|details|summary|table|tr|td|th)\b)"
                            r"(?:\.\.\.|reto|n|[^<>\n]*\s[^<>\n]*)>")
CODIGO = re.compile(r"```.*?```|`[^`\n]*`", re.DOTALL)


def fila(comprobacion: str, ok: bool, detalle: str = "") -> dict:
    return {"comprobacion": comprobacion, "ok": ok, "detalle": detalle}


def comprobar_documentos(raiz: Path) -> list[dict]:
    """Una fila por documento de ``DOCUMENTOS``: existe, tiene al menos 300 caracteres y no le quedan huecos de la
    plantilla (``PATRON_RELLENO``, sin contar los bloques e intervalos de código, ``CODIGO``). El detalle es
    «no existe», «N caracteres» o, si quedan huecos, «N caracteres; M huecos de plantilla sin rellenar»."""
    filas = []
    for relativo in DOCUMENTOS:
        nombre = f"documento {relativo}"
        ruta = raiz / relativo
        if not ruta.is_file():
            filas.append(fila(nombre, False, "no existe"))
            continue
        texto = ruta.read_text(encoding="utf-8", errors="replace")
        huecos = len(PATRON_RELLENO.findall(CODIGO.sub("", texto)))
        detalle = f"{len(texto)} caracteres"
        if huecos:
            detalle += f"; {huecos} huecos de plantilla sin rellenar"
        filas.append(fila(nombre, len(texto) >= 300 and huecos == 0, detalle))
    return filas


def comprobar_golden(raiz: Path, minimo: int = 30) -> dict:
    """``evals/golden_set.jsonl``: al menos ``minimo`` líneas JSON válidas con ``id``, ``entrada`` y ``esperado``,
    y presencia de los cinco tipos de ``TIPOS_GOLDEN`` (campo ``tipo``). El detalle indica los casos válidos y los tipos que faltan."""
    ruta = raiz / "evals" / "golden_set.jsonl"
    if not ruta.is_file():
        return fila("conjunto dorado", False, "no existe evals/golden_set.jsonl")
    validos, tipos = 0, set()
    for linea in ruta.read_text(encoding="utf-8", errors="replace").splitlines():
        if not linea.strip():
            continue
        try:
            caso = json.loads(linea)
        except json.JSONDecodeError:
            continue
        if isinstance(caso, dict) and all(caso.get(c) for c in ("id", "entrada", "esperado")):
            validos += 1
            tipos.add(caso.get("tipo"))
    faltan = sorted(TIPOS_GOLDEN - tipos)
    detalle = f"{validos} casos válidos" + (f"; faltan tipos: {', '.join(faltan)}" if faltan else "")
    return fila("conjunto dorado", validos >= minimo and not faltan, detalle)


def contar_pruebas(raiz: Path) -> dict:
    """Número de funciones ``test_*`` en los ``test_*.py`` de ``tests/`` (con ``ast``). Correcto si hay 10 o más."""
    total = 0
    carpeta = raiz / "tests"
    for ruta in sorted(carpeta.rglob("test_*.py")) if carpeta.is_dir() else []:
        try:
            arbol = ast.parse(ruta.read_text(encoding="utf-8", errors="replace"))
        except SyntaxError:
            continue
        total += sum(1 for nodo in ast.walk(arbol)
                     if isinstance(nodo, (ast.FunctionDef, ast.AsyncFunctionDef)) and nodo.name.startswith("test_"))
    return fila("pruebas automáticas", total >= 10, f"{total} pruebas")


def buscar_secretos(raiz: Path) -> dict:
    """Correcto si no hay fichero ``.env`` y ningún ``.py``, ``.md``, ``.json``, ``.yml`` o ``.toml`` (fuera de ``.venv``)
    contiene un patrón de ``PATRONES_SECRETOS``. El detalle lista los ficheros problemáticos (rutas relativas con «/»)."""
    problematicos = [".env"] if (raiz / ".env").exists() else []
    excluidas = {".venv", "venv", ".git", "__pycache__", "node_modules"}
    encontrados = []
    for ruta in raiz.rglob("*"):
        relativa = ruta.relative_to(raiz)
        if not ruta.is_file() or ruta.suffix not in (".py", ".md", ".json", ".yml", ".toml"):
            continue
        if any(parte in excluidas for parte in relativa.parts):
            continue
        texto = ruta.read_text(encoding="utf-8", errors="replace")
        if any(re.search(patron, texto) for patron in PATRONES_SECRETOS):
            encontrados.append(relativa.as_posix())
    problematicos += sorted(encontrados)
    return fila("sin secretos", not problematicos, ", ".join(problematicos) or "ninguno")


def verificar(raiz: Path | str) -> list[dict]:
    """Todas las comprobaciones: documentos, conjunto dorado, pruebas, secretos, y existencia de ``app.py``,
    ``requirements.txt`` y una carpeta ``rag/``."""
    raiz = Path(raiz)
    filas = comprobar_documentos(raiz)
    filas += [comprobar_golden(raiz), contar_pruebas(raiz), buscar_secretos(raiz)]
    filas.append(fila("existe app.py", (raiz / "app.py").is_file()))
    filas.append(fila("existe requirements.txt", (raiz / "requirements.txt").is_file()))
    filas.append(fila("existe carpeta rag/", (raiz / "rag").is_dir()))
    return filas


def informe(filas: list[dict]) -> str:
    """Tabla | Comprobación | Resultado | Detalle | (✅/❌) y la línea «Entrega completa: sí» o «Entrega completa: no (N pendientes)»."""
    lineas = ["| Comprobación | Resultado | Detalle |", "| --- | --- | --- |"]
    lineas += [f"| {f['comprobacion']} | {'✅' if f['ok'] else '❌'} | {f['detalle']} |" for f in filas]
    pendientes = sum(1 for f in filas if not f["ok"])
    lineas += ["", "Entrega completa: sí" if not pendientes else f"Entrega completa: no ({pendientes} pendientes)"]
    return "\n".join(lineas)


if __name__ == "__main__":
    carpeta = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    print(informe(verificar(carpeta)))
