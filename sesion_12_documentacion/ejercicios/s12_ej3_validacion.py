"""Sesión 12 - Ejercicio 3: validación del documento generado (reglas + LLM como juez + muestreo humano).

    python sesion_12_documentacion/ejercicios/s12_ej3_validacion.py
"""

from __future__ import annotations

import random
import re
import sys
import math
from pathlib import Path

from pydantic import BaseModel, Field

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from comun import llm  # noqa: E402
from s12_ej2_generacion import SECCIONES  # noqa: E402


class Juicio(BaseModel):
    puntuacion: int = Field(ge=1, le=5, description="1 = inaceptable, 5 = excelente")
    cumple: bool
    motivos: list[str]


def comprobaciones(informe: str, completados: int, comprometidos: int) -> list[dict]:
    """Comprobaciones deterministas. Una fila ``{"comprobacion", "ok", "detalle"}`` por cada una:

    1. «secciones»: las seis ``SECCIONES`` aparecen como títulos ``## `` y en orden.
    2. «semaforo»: los colores de la tabla de semáforo son todos Verde, Ámbar o Rojo.
    3. «cifras»: aparece «<completados> de <comprometidos> puntos».
    4. «resumen_tres_lineas»: la sección 1 tiene exactamente tres líneas no vacías.
    """
    titulos = re.findall(r"^##\s+(.+)$", informe, flags=re.MULTILINE)
    secciones_ok = titulos == SECCIONES

    seccion_semaforo = re.search(r"^## 2\. Semáforo\s*$\n(.*?)(?=^##\s)", informe, flags=re.MULTILINE | re.DOTALL)
    colores = re.findall(r"\b(Verde|Ámbar|Rojo)\b", seccion_semaforo.group(1) if seccion_semaforo else "")
    semaforo_ok = bool(colores) and all(color in {"Verde", "Ámbar", "Rojo"} for color in colores)

    cifras_ok = f"{completados} de {comprometidos} puntos" in informe

    seccion_resumen = re.search(r"^## 1\. Resumen\s*$\n(.*?)(?=^##\s)", informe, flags=re.MULTILINE | re.DOTALL)
    resumen_lineas = [linea.strip() for linea in seccion_resumen.group(1).splitlines() if linea.strip()] if seccion_resumen else []
    resumen_ok = len(resumen_lineas) == 3

    return [
        {"comprobacion": "secciones", "ok": secciones_ok, "detalle": "Secciones esperadas en orden" if secciones_ok else "Faltan secciones o están fuera de orden"},
        {"comprobacion": "semaforo", "ok": semaforo_ok, "detalle": "Colores válidos" if semaforo_ok else "Se encontraron colores no válidos o ninguna tabla"},
        {"comprobacion": "cifras", "ok": cifras_ok, "detalle": f"{completados} de {comprometidos} puntos" if cifras_ok else "Cifra de avance no encontrada"},
        {"comprobacion": "resumen_tres_lineas", "ok": resumen_ok, "detalle": "Tres líneas no vacías" if resumen_ok else f"Se encontraron {len(resumen_lineas)} líneas"},
    ]


RUBRICA = ("Evalúa el informe de estado frente a los datos de origen: (1) todas las cifras coinciden con los datos; "
           "(2) no afirma nada que no esté en los datos; (3) el resumen es claro para un director; "
           "(4) los riesgos que hay que escalar están señalados.")


def juzgar(informe: str, datos_origen: str, rubrica: str = RUBRICA) -> Juicio:
    """LLM como juez con salida estructurada ``Juicio`` (temperatura 0)."""
    entrada = f"{rubrica}\n\nDATOS DE ORIGEN:\n{datos_origen}\n\nINFORME A EVALUAR:\n{informe}"
    return llm.estructurado(entrada, Juicio, temperatura=0)


def muestra_revision(elementos: list[str], porcentaje: float, semilla: int = 42, minimo: int = 1) -> list[str]:
    """Muestra aleatoria reproducible para revisión humana: ``max(minimo, ceil(n × porcentaje / 100))`` elementos
    (sin superar n), conservando el orden original."""
    if not elementos:
        return []
    cantidad = min(len(elementos), max(minimo, math.ceil(len(elementos) * porcentaje / 100)))
    indices = sorted(random.Random(semilla).sample(range(len(elementos)), cantidad))
    return [elementos[indice] for indice in indices]


def informe_validacion(nombre: str, filas: list[dict], juicio: Juicio | None) -> str:
    """Markdown: «## Validación de <nombre>», tabla | Comprobación | Resultado | Detalle | (✅ / ❌) y, si hay juicio,
    «Juez: <puntuación>/5 · cumple: sí|no» seguido de los motivos en viñetas. Termina con «Veredicto: APTO» si todas
    las comprobaciones pasan y el juez (si lo hay) dice que cumple; si no, «Veredicto: REVISIÓN HUMANA»."""
    lineas = [f"## Validación de {nombre}", "", "| Comprobación | Resultado | Detalle |", "| --- | --- | --- |"]
    for fila in filas:
        resultado = "✅" if fila["ok"] else "❌"
        lineas.append(f"| {fila['comprobacion']} | {resultado} | {fila['detalle']} |")
    if juicio is not None:
        lineas.extend([
            "",
            f"Juez: {juicio.puntuacion}/5 · cumple: {'sí' if juicio.cumple else 'no'}",
            *[f"- {motivo}" for motivo in juicio.motivos],
        ])
    todas_las_comprobaciones = all(fila["ok"] for fila in filas)
    juez_aprobado = juicio is None or juicio.cumple
    lineas.append(f"Veredicto: {'APTO' if todas_las_comprobaciones and juez_aprobado else 'REVISIÓN HUMANA'}")
    return "\n".join(lineas)


if __name__ == "__main__":
    from s12_ej2_generacion import DATOS_EJEMPLO, generar_informe, resumen_con_llm

    informe = generar_informe(DATOS_EJEMPLO, resumen_con_llm(DATOS_EJEMPLO))
    filas = comprobaciones(informe, DATOS_EJEMPLO.completados, DATOS_EJEMPLO.comprometidos)
    juicio = juzgar(informe, repr(DATOS_EJEMPLO))
    print(informe_validacion("informe semanal Faro 2.0", filas, juicio))
    print("\nMuestra para revisión humana (20 % de 12 actas):", muestra_revision([f"acta_{i}" for i in range(12)], 20))
