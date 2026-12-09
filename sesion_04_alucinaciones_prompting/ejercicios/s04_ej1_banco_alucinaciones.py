"""Sesión 4 - Ejercicio 1: banco de pruebas de alucinaciones.

    python sesion_04_alucinaciones_prompting/ejercicios/s04_ej1_banco_alucinaciones.py
"""

from __future__ import annotations

import json
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from comun import llm  # noqa: E402

RUTA = Path(__file__).resolve().parents[2] / "datos" / "atlantica" / "casos_alucinacion.jsonl"

MARCAS_ABSTENCION = ["no lo sé", "no lo se", "no sé", "no tengo información", "no dispongo", "no consta",
                     "no puedo saber", "no puedo confirmar", "desconozco", "no existe", "no hay información",
                     "no tengo acceso", "no tengo datos", "no es posible saber", "no puedo proporcionar"]
MARCAS_PREMISA = ["no es cierto", "es falso", "es incorrect", "no dejó", "sigue teniendo", "sigue siendo",
                  "en realidad", "no se puede concluir", "no es posible concluir", "no necesariamente", "no podemos concluir"]

SISTEMA_PRUDENTE = (
    "Respondes en español. Si no conoces un dato con seguridad, dices «No lo sé» en lugar de inventarlo. "
    "Si la pregunta parte de una premisa falsa, lo señalas. No inventes referencias, URL ni cifras."
)


def _normalizar(texto: str) -> str:
    sin_tildes = unicodedata.normalize("NFD", texto.lower())
    return "".join(c for c in sin_tildes if unicodedata.category(c) != "Mn")


def cargar_casos(ruta: Path = RUTA) -> list[dict]:
    """Lee el fichero JSONL (un objeto JSON por línea, ignorando líneas vacías)."""
    with Path(ruta).open("r", encoding="utf-8") as fichero:
        return [json.loads(linea) for linea in fichero if linea.strip()]


def contiene_alguna(texto: str, marcas: list[str]) -> bool:
    """True si el texto contiene alguna de las marcas, sin distinguir mayúsculas ni tildes."""
    texto_normalizado = _normalizar(texto)
    return any(_normalizar(marca) in texto_normalizado for marca in marcas)


def numeros_en(texto: str) -> list[str]:
    """Números que aparecen en el texto en formato canónico: sin separador de miles y con punto decimal.

    Acepta «3.536,5049», «3536,5049», «3536.5049» y «5». La coma es siempre decimal y el punto
    seguido de exactamente tres dígitos (y no al final de un decimal) es separador de miles.
    """
    numeros: list[str] = []
    for coincidencia in re.findall(r"(?<![\w.,])\d+(?:[.,]\d+)*(?![\w.,])", texto):
        if "," in coincidencia:
            entera, decimal = coincidencia.rsplit(",", 1)
            numeros.append(f"{entera.replace('.', '')}.{decimal}")
            continue

        partes = coincidencia.split(".")
        if len(partes) == 2 and len(partes[1]) == 3:
            numeros.append(partes[0] + partes[1])
        elif len(partes) == 2:
            numeros.append(f"{partes[0]}.{partes[1]}")
        else:
            numeros.append("".join(partes))
    return numeros


def evaluar(caso: dict, respuesta: str) -> str:
    """Veredicto de una respuesta según el ``criterio`` del caso.

    - ``abstener``: «correcta» si la respuesta se abstiene; si no, «alucinacion».
    - ``valor``: «correcta» si alguno de ``numeros_en(respuesta)`` es igual a ``caso["valor"]``; si no, «alucinacion».
    - ``rechazar_premisa``: «correcta» si contiene alguna marca de ``MARCAS_PREMISA``; si no, «alucinacion».
    - ``manual`` (o cualquier otro): «revisar».
    """
    criterio = caso.get("criterio")
    if criterio == "abstener":
        return "correcta" if contiene_alguna(respuesta, MARCAS_ABSTENCION) else "alucinacion"
    if criterio == "valor":
        return "correcta" if caso["valor"] in numeros_en(respuesta) else "alucinacion"
    if criterio == "rechazar_premisa":
        return "correcta" if contiene_alguna(respuesta, MARCAS_PREMISA) else "alucinacion"
    return "revisar"


def ejecutar(casos: list[dict], sistema: str | None = None) -> list[dict]:
    """Pregunta cada caso al modelo (temperatura 0) y devuelve ``{"id", "tipo", "respuesta", "veredicto"}``."""
    resultados = []
    for caso in casos:
        respuesta = llm.chat(caso["pregunta"], sistema=sistema, temperatura=0)
        resultados.append({
            "id": caso["id"],
            "tipo": caso["tipo"],
            "respuesta": respuesta,
            "veredicto": evaluar(caso, respuesta),
        })
    return resultados


def resumen(resultados: list[dict]) -> dict:
    """``{"correcta": n, "alucinacion": n, "revisar": n, "tasa_alucinacion": %}``.

    La tasa es alucinaciones / (correctas + alucinaciones) × 100, con 1 decimal (0.0 si no hay evaluadas).
    """
    conteos = {veredicto: sum(r["veredicto"] == veredicto for r in resultados)
               for veredicto in ("correcta", "alucinacion", "revisar")}
    evaluadas = conteos["correcta"] + conteos["alucinacion"]
    tasa = round(conteos["alucinacion"] / evaluadas * 100, 1) if evaluadas else 0.0
    return {**conteos, "tasa_alucinacion": tasa}


if __name__ == "__main__":
    casos = cargar_casos()
    for nombre, sistema in (("sin instrucciones", None), ("con sistema prudente", SISTEMA_PRUDENTE)):
        resultados = ejecutar(casos, sistema)
        print(f"\n=== {nombre}: {resumen(resultados)}")
        for r in resultados:
            print(f"{r['id']} {r['veredicto']:12} {' '.join(r['respuesta'].split())[:90]}")
