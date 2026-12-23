#!/usr/bin/env python3
"""Verifica que un proyecto de agente local cumpla las puertas mínimas de la metodología.

Uso:
    python scripts/verificar_agente.py <ruta-del-proyecto>

Solo usa la biblioteca estándar de Python. Código de salida:
    0 -> todos los controles obligatorios pasan (puede haber avisos)
    1 -> falta algún control obligatorio
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

TIPOS_GOLDEN = ("normativa", "tarea", "ambigua", "fuera_de_alcance", "seguridad")
EXTENSIONES_CODIGO = {".py", ".env.example", ".md", ".yaml", ".yml", ".json", ".toml"}
CARPETAS_IGNORADAS = {".git", ".venv", "venv", "__pycache__", "node_modules", "indices", ".pytest_cache"}
PATRONES_SECRETO = [
    ("OpenAI/API key", re.compile(r"\bsk-[A-Za-z0-9]{20,}\b")),
    ("AWS Access Key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("GitHub token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{25,}\b")),
    ("Private key block", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")),
]


def escanear_secretos(raiz: Path) -> list[str]:
    hallazgos: list[str] = []
    for ruta in raiz.rglob("*"):
        if not ruta.is_file():
            continue
        if any(parte in CARPETAS_IGNORADAS for parte in ruta.relative_to(raiz).parts):
            continue
        if ruta.name == ".env":
            continue
        if ruta.suffix.lower() not in EXTENSIONES_CODIGO and ruta.name != ".env.example":
            continue
        try:
            texto = ruta.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        for etiqueta, patron in PATRONES_SECRETO:
            if patron.search(texto):
                hallazgos.append(f"{ruta.relative_to(raiz)} ({etiqueta})")
    return hallazgos


def revisar_golden(ruta: Path) -> tuple[list[str], list[str], dict[str, int]]:
    errores: list[str] = []
    avisos: list[str] = []
    conteo = {t: 0 for t in TIPOS_GOLDEN}
    lineas = [l for l in ruta.read_text(encoding="utf-8").splitlines() if l.strip()]
    ids_vistos: set[str] = set()

    for num, linea in enumerate(lineas, start=1):
        try:
            caso = json.loads(linea)
        except json.JSONDecodeError as exc:
            errores.append(f"golden_set.jsonl línea {num}: JSON inválido ({exc.msg})")
            continue
        for campo in ("id", "entrada", "esperado", "tipo"):
            if not caso.get(campo):
                errores.append(f"golden_set.jsonl línea {num}: falta el campo obligatorio '{campo}'")
        cid = caso.get("id")
        if cid in ids_vistos:
            errores.append(f"golden_set.jsonl línea {num}: id duplicado '{cid}'")
        ids_vistos.add(str(cid))
        tipo = caso.get("tipo")
        if tipo in conteo:
            conteo[tipo] += 1
        else:
            errores.append(f"golden_set.jsonl línea {num}: tipo '{tipo}' no está en {TIPOS_GOLDEN}")

    total = sum(conteo.values())
    if total < 30:
        avisos.append(f"golden_set.jsonl tiene {total} casos (objetivo para piloto: >= 30)")
    faltantes = [t for t, n in conteo.items() if n == 0]
    if faltantes:
        avisos.append(f"golden_set.jsonl sin casos de tipo: {', '.join(faltantes)}")
    return errores, avisos, conteo


def verificar(raiz: Path) -> int:
    ok: list[str] = []
    avisos: list[str] = []
    errores: list[str] = []

    if not raiz.is_dir():
        print(f"ERROR: la ruta no existe o no es un directorio: {raiz}")
        return 1

    # 1. Estructura básica y reproducibilidad
    for requerido in ("README.md", ".env.example", ".gitignore", "tests"):
        if (raiz / requerido).exists():
            ok.append(f"Existe {requerido}")
        else:
            errores.append(f"Falta {requerido}")

    gitignore = raiz / ".gitignore"
    if gitignore.exists():
        contenido_gi = gitignore.read_text(encoding="utf-8", errors="ignore")
        for patron in (".env", "indices"):
            if patron not in contenido_gi:
                avisos.append(f".gitignore no parece ignorar '{patron}'")

    if (raiz / "requirements.txt").exists() or (raiz / "pyproject.toml").exists():
        ok.append("Dependencias declaradas (requirements.txt o pyproject.toml)")
    else:
        avisos.append("Falta requirements.txt o pyproject.toml")

    # 2. Carpetas de la arquitectura
    for opcional in ("agente", "rag", "herramientas", "evals", "prompts", "docs"):
        if (raiz / opcional).is_dir():
            ok.append(f"Carpeta {opcional}/ presente")
        else:
            avisos.append(f"Carpeta recomendada ausente: {opcional}/")

    # 3. Conjunto dorado
    golden = raiz / "evals" / "golden_set.jsonl"
    conteo_golden: dict[str, int] = {}
    if golden.exists():
        e_g, a_g, conteo_golden = revisar_golden(golden)
        errores.extend(e_g)
        avisos.extend(a_g)
        if not e_g:
            ok.append(f"golden_set.jsonl válido ({sum(conteo_golden.values())} casos: {conteo_golden})")
    else:
        avisos.append("Falta evals/golden_set.jsonl")

    # 4. Documentación mínima
    for doc in ("docs/matriz_riesgos.md", "docs/ficha_agente.md", "docs/informe_evaluacion.md"):
        if (raiz / doc).exists():
            ok.append(f"Documento {doc} presente")
        else:
            avisos.append(f"Documento recomendado ausente: {doc}")

    carpeta_adr = raiz / "docs" / "adr"
    if carpeta_adr.is_dir() and any(carpeta_adr.glob("ADR-*.md")):
        ok.append(f"ADRs encontrados ({len(list(carpeta_adr.glob('ADR-*.md')))})")
    else:
        avisos.append("No se encontraron ADRs en docs/adr/ADR-*.md")

    # 5. Red teaming y pruebas
    if (raiz / "evals" / "red_teaming.py").exists():
        ok.append("Batería evals/red_teaming.py presente")
    else:
        avisos.append("Falta evals/red_teaming.py")

    tests = list((raiz / "tests").rglob("test_*.py")) if (raiz / "tests").is_dir() else []
    if tests:
        ok.append(f"Pruebas encontradas ({len(tests)} ficheros test_*.py)")
    else:
        avisos.append("No hay ficheros test_*.py en tests/")

    # 6. Escaneo rápido de secretos
    secretos = escanear_secretos(raiz)
    if secretos:
        for hallazgo in secretos:
            errores.append(f"Posible secreto en código: {hallazgo}")
    else:
        ok.append("Sin patrones evidentes de secretos en código")

    print(f"=== Verificación de proyecto de agente: {raiz.resolve()} ===")
    for item in ok:
        print(f"  [OK]    {item}")
    for item in avisos:
        print(f"  [AVISO] {item}")
    for item in errores:
        print(f"  [ERROR] {item}")

    resumen = "APTO (con avisos)" if (not errores and avisos) else ("APTO" if not errores else "NO APTO")
    print(f"\nResultado: {resumen} ({len(ok)} OK, {len(avisos)} avisos, {len(errores)} errores)")
    return 1 if errores else 0


def main() -> int:
    if len(sys.argv) != 2:
        print("Uso: python scripts/verificar_agente.py <ruta-del-proyecto>")
        return 1
    return verificar(Path(sys.argv[1]))


if __name__ == "__main__":
    raise SystemExit(main())
