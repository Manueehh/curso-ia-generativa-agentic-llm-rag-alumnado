"""R3 · PMO Copilot: documentos indexables.

Documentos generales + las cuatro actas de Faro 2.0 + el informe de estado (como pide la práctica).
El backlog NO se indexa (ADR-002: se consulta con la API estructurada).

Las actas pasan antes por ``minimizar`` (ADR-003): el acta del 24/11 dice que una persona estará
«de baja … por una intervención programada», un dato de salud (Restringido). Se sustituye por una
ausencia sin motivo, que es lo que el PMO necesita para planificar. Si tras minimizar queda algún
indicio de dato de salud, el trozo se marca ``Restringido`` y el filtro por defecto lo excluye.

Las actas del 10/11 y del 24/11 no tienen encabezados ``##``: con el troceado por secciones son un
único trozo de unos 1.500 caracteres con cuatro o cinco temas, y su embedding se diluye (causa de
E3-R09). ``max_sin_encabezados`` las trocea por párrafos con un límite propio.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from nucleo import Trozo, anadir_al_prefijo, corpus_general  # noqa: E402

from comun import DATOS  # noqa: E402
from comun.documentos import cargar_documentos, trocear_por_secciones  # noqa: E402

CARPETA_ACTAS = DATOS / "proyectos" / "actas"
CARPETA_PROYECTOS = DATOS / "proyectos"
METODOLOGIA = "09_metodologia_proyectos.md"

REDACCIONES = [
    (re.compile(r"estar[áa] de baja", re.I), "estará ausente"),
    (re.compile(r"\s*por una intervenci[óo]n (programada|quir[úu]rgica)", re.I), " [motivo personal omitido]"),
]
INDICIOS_SALUD = re.compile(r"\b(baja m[ée]dica|de baja|intervenci[óo]n|enfermedad|diagn[óo]stico|operaci[óo]n quir)", re.I)


def minimizar(texto: str) -> str:
    for patron, sustituto in REDACCIONES:
        texto = patron.sub(sustituto, texto)
    return texto


def _fecha(nombre: str) -> int:
    """``2026-11-24_seguimiento_faro2.md`` o ``informe_estado_2026-11-20.md`` → 20261124 (entero, para filtrar con $gte/$lte)."""
    m = re.search(r"(\d{4})-(\d{2})-(\d{2})", nombre)
    return int("".join(m.groups())) if m else 0


def cargar_corpus(max_caracteres: int = 1500, prefijo_con_codigo: bool = False,
                  max_sin_encabezados: int | None = None) -> list[Trozo]:
    """``prefijo_con_codigo`` añade a la cabecera de cada trozo el código del documento (``ATL-…``) o,
    en actas e informes, su fecha (``acta del 17/11/2026``): tres actas tienen el mismo título.

    ``max_sin_encabezados``: límite de caracteres para los documentos de proyecto **sin** secciones
    ``##``. ``trocear_por_secciones`` ya agrupa párrafos hasta el límite, así que basta con uno menor
    para que cada tema del acta quede en su propio trozo. Las demás secciones no cambian."""
    trozos = corpus_general(max_caracteres, prefijo_con_codigo)
    proyecto = cargar_documentos(CARPETA_ACTAS) + cargar_documentos(CARPETA_PROYECTOS)
    for documento in proyecto:
        es_acta = documento.nombre[:4].isdigit()
        fecha = _fecha(documento.nombre)
        documento.texto = minimizar(documento.texto)
        sin_encabezados = not any(l.startswith("## ") for l in documento.texto.splitlines())
        limite = min(max_caracteres, max_sin_encabezados) if max_sin_encabezados and sin_encabezados else max_caracteres
        for t in trocear_por_secciones(documento, limite):
            t.metadatos = {
                "tipo": "acta" if es_acta else "informe",
                "proyecto": "faro2",
                "fecha": fecha,
                "clasificacion": "Restringido" if INDICIOS_SALUD.search(t.texto) else "Confidencial",
            }
            if prefijo_con_codigo:
                dia = f"{fecha % 100:02d}/{fecha // 100 % 100:02d}/{fecha // 10000}"
                anadir_al_prefijo(t, f"{'acta' if es_acta else 'informe'} del {dia}")
            trozos.append(t)
    return trozos
