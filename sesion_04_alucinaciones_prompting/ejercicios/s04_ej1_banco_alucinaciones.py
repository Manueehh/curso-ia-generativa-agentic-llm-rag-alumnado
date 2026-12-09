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
    with open(ruta, encoding="utf-8") as f:
        return [json.loads(linea) for linea in f if linea.strip()]


def contiene_alguna(texto: str, marcas: list[str]) -> bool:
    """True si el texto contiene alguna de las marcas, sin distinguir mayúsculas ni tildes."""
    normal = _normalizar(texto)
    return any(_normalizar(marca) in normal for marca in marcas)


def numeros_en(texto: str) -> list[str]:
    """Números que aparecen en el texto en formato canónico: sin separador de miles y con punto decimal.

    Acepta «3.536,5049», «3536,5049», «3536.5049» y «5». La coma es siempre decimal y el punto
    seguido de exactamente tres dígitos (y no al final de un decimal) es separador de miles.
    """
    numeros = []
    for bruto in re.findall(r"\d+(?:[.,]\d+)*", texto):
        if "," in bruto:
            # La coma es siempre decimal; los puntos de la parte entera son de miles.
            entero, _, decimal = bruto.partition(",")
            numeros.append(entero.replace(".", "") + "." + decimal.replace(",", "").replace(".", ""))
            continue
        partes = bruto.split(".")
        if len(partes) == 1 or all(len(p) == 3 for p in partes[1:]):
            numeros.append("".join(partes))  # «5» o «48.379»: los puntos son de miles
        else:
            # El último punto, que no va seguido de exactamente tres dígitos, es el decimal.
            numeros.append("".join(partes[:-1]) + "." + partes[-1])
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
        correcta = contiene_alguna(respuesta, MARCAS_ABSTENCION)
    elif criterio == "valor":
        correcta = str(caso["valor"]) in numeros_en(respuesta)
    elif criterio == "rechazar_premisa":
        correcta = contiene_alguna(respuesta, MARCAS_PREMISA)
    else:
        return "revisar"
    return "correcta" if correcta else "alucinacion"


def ejecutar(casos: list[dict], sistema: str | None = None) -> list[dict]:
    """Pregunta cada caso al modelo (temperatura 0) y devuelve ``{"id", "tipo", "respuesta", "veredicto"}``."""
    resultados = []
    for caso in casos:
        respuesta = llm.chat(caso["pregunta"], sistema=sistema, temperatura=0)
        resultados.append({"id": caso["id"], "tipo": caso.get("tipo", ""), "respuesta": respuesta,
                           "veredicto": evaluar(caso, respuesta)})
    return resultados


def resumen(resultados: list[dict]) -> dict:
    """``{"correcta": n, "alucinacion": n, "revisar": n, "tasa_alucinacion": %}``.

    La tasa es alucinaciones / (correctas + alucinaciones) × 100, con 1 decimal (0.0 si no hay evaluadas).
    """
    cuenta = {v: sum(1 for r in resultados if r["veredicto"] == v) for v in ("correcta", "alucinacion", "revisar")}
    evaluadas = cuenta["correcta"] + cuenta["alucinacion"]
    cuenta["tasa_alucinacion"] = round(cuenta["alucinacion"] / evaluadas * 100, 1) if evaluadas else 0.0
    return cuenta


if __name__ == "__main__":
    casos = cargar_casos()
    for nombre, sistema in (("sin instrucciones", None), ("con sistema prudente", SISTEMA_PRUDENTE)):
        resultados = ejecutar(casos, sistema)
        print(f"\n=== {nombre}: {resumen(resultados)}")
        for r in resultados:
            print(f"{r['id']} {r['veredicto']:12} {' '.join(r['respuesta'].split())[:90]}")
