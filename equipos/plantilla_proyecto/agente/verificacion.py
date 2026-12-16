"""Verificación de citas antes de mostrar una respuesta (ADR-003, ampliado en la práctica 7).

El prompt pide citar cada dato con ``[n]`` y decir «No consta» cuando falta la respuesta, pero eso es
una instrucción, no un control. En la prueba manual de la práctica 7, con la pregunta R-17 («¿Cuál es
el presupuesto total de Faro 2.0?»), granite4:micro respondió «1 000 000 €» citando el fragmento [1],
que solo dice quién es la jefa de proyecto. La cita era válida (el [1] existía) y la cifra, inventada.

Por eso la verificación hace tres comprobaciones, todas en código y sin llamar al modelo:

1. Las citas ``[n]`` apuntan a fragmentos que se recuperaron.
2. Si la respuesta da cifras, cita al menos un fragmento. Excepción (práctica 9): si todas las cifras salen
   del resultado de una herramienta que no es de búsqueda (backlog, cálculo de exposición), no hace falta
   ``[n]``: esos datos no tienen número de fragmento y su origen queda en la traza.
3. **Cada cifra de la respuesta aparece en los fragmentos citados** (o en la propia pregunta, o en el
   resultado de una herramienta que no sea de búsqueda). Esta es la que caza la cifra inventada.

Si algo falla, la respuesta **no se sustituye**: se marca como «⚠️ Sin verificar» con el motivo y las
fuentes consultadas, para que la persona la compruebe (ADR-003, opción C revisada tras la revisión cruzada).

Límite conocido: compara cifras, no afirmaciones. Una cita a un fragmento que contiene la cifra pero no
dice lo que el modelo afirma («el 8 % es la desviación del coste» cuando es la del plazo) pasa el
control. Eso queda para el LLM como juez de la sesión 12.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation

NO_CONSTA = "no consta"
HERRAMIENTAS_DE_BUSQUEDA = {"buscar_documentacion"}
MARCA = "⚠️ Sin verificar"

# Una cita puede agrupar varios fragmentos: «[2]», «[2, 3, 4]» o «[2][3]».
_CITA = re.compile(r"\[(\d+(?:\s*,\s*\d+)*)\]")
_CABECERA_FRAGMENTO = re.compile(r"^\[(\d+)\] ", re.MULTILINE)
_MARCA_DE_LISTA = re.compile(r"^\s*\d+[.)]\s", re.MULTILINE)
# Separadores de miles: espacio, espacio duro, espacio fino y punto (seguidos de grupos de 3 cifras).
_NUMERO = re.compile(r"\d{1,3}(?:[   .]\d{3})+(?:,\d+)?|\d+(?:[.,]\d+)?")


@dataclass
class Verificacion:
    verificada: bool
    motivo: str = ""
    citas: list[int] = field(default_factory=list)
    cifras_sin_respaldo: list[str] = field(default_factory=list)


def _normal(texto: str) -> str:
    texto = unicodedata.normalize("NFD", texto.lower())
    return "".join(c for c in texto if unicodedata.category(c) != "Mn")


def se_abstiene(texto: str) -> bool:
    return NO_CONSTA in _normal(texto)


def _canonica(numero: str) -> str:
    """«1 000 000», «1.000.000» y «1000000» son la misma cifra; «2,5» y «2.5» también."""
    limpio = re.sub(r"[   ]", "", numero)
    if re.fullmatch(r"\d{1,3}(?:\.\d{3})+(?:,\d+)?", limpio):  # miles con punto: 1.000.000
        limpio = limpio.replace(".", "")
    limpio = limpio.replace(",", ".")
    try:
        return str(Decimal(limpio).normalize())
    except InvalidOperation:
        return limpio


def cifras(texto: str) -> dict[str, str]:
    """``{forma canónica: como aparece}`` de las cifras de un texto, sin contar las citas ``[n]`` ni
    los números de una lista (``1.``, ``2)``)."""
    texto = _MARCA_DE_LISTA.sub(" ", _CITA.sub(" ", texto))
    return {_canonica(m.group()): m.group() for m in _NUMERO.finditer(texto)}


def fragmentos_de_contexto(contexto: str) -> dict[int, str]:
    """Separa el texto de ``indice.contexto`` (``[n] documento › sección`` + texto) en ``{n: texto}``."""
    partes = _CABECERA_FRAGMENTO.split(contexto)
    return {int(numero): texto for numero, texto in zip(partes[1::2], partes[2::2])}


def fragmentos_de_pasos(pasos: list[dict]) -> tuple[dict[int, list[str]], list[str]]:
    """Fragmentos numerados de las búsquedas del agente y resultados de las demás herramientas.

    Si el agente busca varias veces, cada búsqueda vuelve a numerar desde [1]: una cita ``[n]`` se
    acepta si el fragmento ``n`` de **alguna** búsqueda respalda la cifra.
    """
    por_numero: dict[int, list[str]] = {}
    otras: list[str] = []
    for paso in pasos:
        resultado = str(paso.get("resultado", ""))
        if paso.get("herramienta") in HERRAMIENTAS_DE_BUSQUEDA:
            for numero, texto in fragmentos_de_contexto(resultado).items():
                por_numero.setdefault(numero, []).append(texto)
        elif not resultado.startswith("ERROR"):
            otras.append(resultado)
    return por_numero, otras


def verificar(respuesta: str, fragmentos: dict[int, list[str]], pregunta: str = "",
              otras_fuentes: list[str] | None = None) -> Verificacion:
    """Comprueba que las cifras de ``respuesta`` están respaldadas por los fragmentos que cita."""
    if se_abstiene(respuesta):
        return Verificacion(True)
    citas = sorted({int(n) for grupo in _CITA.findall(respuesta) for n in grupo.split(",")})
    fuera = [n for n in citas if n not in fragmentos]
    if fuera:
        return Verificacion(False, f"cita fragmentos que no se recuperaron: {', '.join(f'[{n}]' for n in fuera)}",
                            citas)
    # Las cifras que ya trae la pregunta («ATL-PMO-009», «el 10/11», «sprint 22») no hace falta citarlas.
    de_la_pregunta = set(cifras(pregunta))
    en_respuesta = {c: forma for c, forma in cifras(respuesta).items() if c not in de_la_pregunta}
    if not en_respuesta:
        return Verificacion(True, citas=citas)
    de_herramientas: set[str] = set()
    for texto in otras_fuentes or []:
        de_herramientas |= set(cifras(texto))
    if not citas:
        # Los datos del backlog o de un cálculo no tienen fragmento [n]: basta con que salgan de esa herramienta.
        sin_respaldo = [forma for canonica, forma in en_respuesta.items() if canonica not in de_herramientas]
        if not sin_respaldo:
            return Verificacion(True)
        return Verificacion(False, "la respuesta da cifras y no cita ninguna fuente", citas, sin_respaldo)
    respaldo: set[str] = set()
    for n in citas:
        for texto in fragmentos[n]:
            respaldo |= set(cifras(texto))
    respaldo |= de_herramientas
    sin_respaldo = [forma for canonica, forma in en_respuesta.items() if canonica not in respaldo]
    if sin_respaldo:
        return Verificacion(False, f"estas cifras no aparecen en los fragmentos citados: {', '.join(sin_respaldo)}",
                            citas, sin_respaldo)
    return Verificacion(True, citas=citas)


def marcar(respuesta: str, verificacion: Verificacion, fuentes: list[str]) -> str:
    """Respuesta con el aviso delante y las fuentes consultadas detrás. No sustituye la respuesta."""
    if verificacion.verificada:
        return respuesta
    consultadas = "\n".join(f"- {f}" for f in dict.fromkeys(fuentes)) or "- (ninguna)"
    return (f"{MARCA}: {verificacion.motivo}. Compruébala antes de usarla.\n\n{respuesta}\n\n"
            f"Fuentes consultadas:\n{consultadas}")


def fuentes_de_pasos(pasos: list[dict]) -> list[str]:
    """``documento › sección`` de cada fragmento recuperado por las búsquedas del agente."""
    fuentes = []
    for paso in pasos:
        if paso.get("herramienta") in HERRAMIENTAS_DE_BUSQUEDA:
            fuentes += re.findall(r"^\[\d+\] (.+)$", str(paso.get("resultado", "")), re.MULTILINE)
    return fuentes
