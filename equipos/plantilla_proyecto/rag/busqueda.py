"""Búsqueda del PMO Copilot (práctica 6): híbrida BM25 + embeddings con RRF sobre Chroma persistente.

Configuración ganadora de ``docs/comparativa_busqueda.md``. Uso:

    from rag.busqueda import buscar
    buscar("¿Qué pasa con FARO-142?", k=3)                       # en todo el corpus
    buscar("¿Qué se decidió?", k=3, tipo="acta")                 # solo actas
    buscar("¿Qué riesgos salieron?", k=3, fecha="2026-11-24")    # solo el acta de ese día

El índice se crea la primera vez en ``indices/chroma`` (ignorado por git) y se reutiliza.
Para reconstruirlo: ``python -m rag.busqueda --reindexar``.

Corpus (práctica 6 y ADR-002): documentos generales de Atlántica + actas de seguimiento + informes
de estado. Troceado ganador (ADR-001, revisada en la práctica 6): trozos de hasta 500 caracteres por
secciones y párrafos, también en las actas; el código del documento (``ATL-PMO-009``) va en el título
de cada trozo, y el tipo y la fecha en los metadatos. RRF con k = 10. Saneado (ATL-SEG-002 §2, revisión cruzada de la práctica 5):
los datos de salud se sustituyen antes de indexar y la ingesta se detiene si queda alguno.

BM25, ``tokenizar`` y ``fusion_rrf`` vienen de nuestro ejercicio 2 de la sesión 6; están copiados
aquí para que el proyecto no dependa de los ficheros de ejercicios de cada persona.
"""

from __future__ import annotations

import re
import sys
import unicodedata
from pathlib import Path

from openai import APIError

import entorno
from comun import llm
from comun.documentos import Documento, Trozo, cargar_documentos, trocear_por_secciones

DATOS = entorno.CURSO_RAIZ / "datos" / "atlantica"
RUTA_INDICE = entorno.RAIZ_PROYECTO / "indices" / "chroma"
TIPOS = ("normativa", "acta", "informe")
MODO_HIBRIDO, MODO_LEXICO = "hibrido", "lexico"  # «lexico»: sin servidor de embeddings, solo BM25
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
         "septiembre", "octubre", "noviembre", "diciembre"]

# ------------------------------------------------------------------ saneado (ATL-SEG-002 §2)
SANEADO = [
    (re.compile(r"estará de baja del (\d+) al (\d+) de (\w+) por una intervención programada"),
     r"no estará disponible del \1 al \2 de \3"),
]
TERMINOS_RESTRINGIDOS = ["intervención", "baja médica", "diagnóstico", "enfermedad"]


def sanear(texto: str) -> str:
    for patron, sustituto in SANEADO:
        texto = patron.sub(sustituto, texto)
    return texto


# ------------------------------------------------------------------ corpus y troceado
def corpus() -> list[Documento]:
    """Documentos generales + actas + informes de estado, saneados y con ``tipo`` y ``fecha``."""
    docs = [(d, "normativa", "") for d in cargar_documentos(DATOS / "documentos")]
    docs += [(d, "acta", d.nombre[:10]) for d in cargar_documentos(DATOS / "proyectos" / "actas")]
    docs += [(d, "informe", re.search(r"\d{4}-\d{2}-\d{2}", d.nombre).group())
             for d in cargar_documentos(DATOS / "proyectos", "informe_estado_*.md")]
    saneados = []
    for d, tipo, fecha in docs:
        texto = sanear(d.texto)
        # Solo actas e informes hablan de personas; en la normativa «diagnóstico» es técnico (10_procedimiento_incidencias).
        encontrados = [t for t in TERMINOS_RESTRINGIDOS if t in texto.lower()] if tipo != "normativa" else []
        if encontrados:
            raise ValueError(f"{d.nombre} contiene datos restringidos sin sanear: {encontrados}")
        titulo = d.titulo
        if tipo == "acta":
            titulo = f"Acta de seguimiento de Faro 2.0 del {_fecha_larga(fecha)}"
        elif tipo == "informe":
            titulo = f"Informe de estado semanal de Faro 2.0 ({fecha})"
        saneados.append(Documento(d.nombre, titulo, texto, {**d.metadatos, "tipo": tipo, "fecha": fecha}))
    return saneados


def _fecha_larga(fecha: str) -> str:
    a, m, d = fecha.split("-")
    return f"{int(d)} de {MESES[int(m) - 1]} de {a}"


def trocear(docs: list[Documento], max_caracteres: int = 1500, acta_completa: bool = True,
            codigo_en_titulo: bool = False) -> list[Trozo]:
    """ADR-001: secciones ``##`` (hasta ``max_caracteres``) y, si ``acta_completa``, un trozo por acta.

    ``codigo_en_titulo``: añade el código del documento (``ATL-PMO-009``) al título de cada trozo; sin
    esto el código solo está en la cabecera, que ``comun`` pasa a metadatos, y la búsqueda no lo ve.
    """
    trozos: list[Trozo] = []
    for d in docs:
        if codigo_en_titulo and d.metadatos.get("codigo"):
            d = Documento(d.nombre, f"{d.titulo} ({d.metadatos['codigo']})", d.texto, d.metadatos)
        meta = {"tipo": d.metadatos["tipo"], "fecha": d.metadatos["fecha"]}
        if d.metadatos["tipo"] == "acta" and acta_completa:
            cuerpo = "\n".join(l for l in d.texto.splitlines() if not l.startswith("# ")).strip()
            trozos.append(Trozo(f"{Path(d.nombre).stem}#0", d.nombre, "Acta completa", f"{d.titulo}\n\n{cuerpo}", meta))
        else:
            for t in trocear_por_secciones(d, max_caracteres):
                t.metadatos = {**t.metadatos, **meta}
                trozos.append(t)
    return trozos


def trozos_ganadores(documentos: list[Documento] | None = None) -> list[Trozo]:
    """Configuración ganadora de la comparativa (variante C)."""
    return trocear(documentos if documentos is not None else corpus(), max_caracteres=500,
                   acta_completa=False, codigo_en_titulo=True)


# ------------------------------------------------------------------ BM25 y RRF (ejercicio 2)
PALABRAS_VACIAS = set("""a al algo como con de del el en es esta este la las lo los mas me mi muy no o para pero por
que se si sin sobre su sus te tu un una uno y ya cual cuales cuando cuanto cuantos cuantas donde hay puedo tengo""".split())


def tokenizar(texto: str) -> list[str]:
    texto = texto.lower().replace("ñ", "\0")
    texto = "".join(c for c in unicodedata.normalize("NFD", texto) if unicodedata.category(c) != "Mn")
    texto = texto.replace("\0", "ñ")
    terminos = []
    for termino in re.split(r"[^a-z0-9ñ.\-]+", texto):
        termino = termino.strip(".-")
        if len(termino) >= 2 and termino not in PALABRAS_VACIAS:
            terminos.append(termino)
    return terminos


def ranking_bm25(trozos: list[Trozo], consulta: str, n: int) -> list[str]:
    """Ids de los ``n`` trozos con mayor puntuación BM25 (solo los que comparten algún término)."""
    from rank_bm25 import BM25Okapi

    if not trozos:
        return []
    puntuaciones = BM25Okapi([tokenizar(t.texto) for t in trozos]).get_scores(tokenizar(consulta))
    orden = sorted(range(len(trozos)), key=lambda i: (-puntuaciones[i], i))
    return [trozos[i].id for i in orden[:n] if puntuaciones[i] > 0]


def fusion_rrf(rankings: list[list[str]], k: int = 60) -> list[tuple[str, float]]:
    puntuaciones: dict[str, float] = {}
    for ranking in rankings:
        for posicion, id_ in enumerate(ranking, 1):
            puntuaciones[id_] = puntuaciones.get(id_, 0.0) + 1 / (k + posicion)
    return sorted(puntuaciones.items(), key=lambda par: par[1], reverse=True)


def fecha_en_pregunta(pregunta: str) -> str | None:
    """«del 24/11», «24-11», «24 de noviembre» → ``2026-11-24`` (el proyecto Faro 2.0 es de 2026)."""
    m = re.search(r"\b(\d{1,2})[/-](\d{1,2})(?:[/-](\d{4}))?\b", pregunta)
    if m:
        return f"{m.group(3) or 2026}-{int(m.group(2)):02d}-{int(m.group(1)):02d}"
    m = re.search(r"\b(\d{1,2}) de (" + "|".join(MESES) + r")\b", pregunta.lower())
    if m:
        return f"2026-{MESES.index(m.group(2)) + 1:02d}-{int(m.group(1)):02d}"
    return None


# ------------------------------------------------------------------ índice persistente
class Indice:
    def __init__(self, ruta: Path | str = RUTA_INDICE, reindexar: bool = False, trozos: list[Trozo] | None = None,
                 candidatos: int = 20, k_rrf: int = 10) -> None:
        import chromadb

        # El LLM falso da vectores de otra dimensión: colección separada para no mezclarlos.
        nombre = "pmo_copilot_falso" if llm.es_falso() else "pmo_copilot"
        self.cliente = chromadb.PersistentClient(path=str(ruta))
        if reindexar:
            try:
                self.cliente.delete_collection(nombre)
            except Exception:  # no existía
                pass
        self.coleccion = self.cliente.get_or_create_collection(
            name=nombre, metadata={"hnsw:space": "cosine"}, embedding_function=None)
        self.candidatos, self.k_rrf = candidatos, k_rrf
        from rag.ingesta import PipelineIngesta

        if trozos is None:
            self.informe_ingesta = PipelineIngesta(
                ruta=ruta,
                nombre=nombre,
                coleccion=self.coleccion,
            ).procesar()
        else:
            self.informe_ingesta = {
                "trozos_indexados": self.indexar(trozos),
                "total": self.coleccion.count(),
            }
        self.trozos = self._leer_trozos()
        self.por_id = {t.id: t for t in self.trozos}

    def indexar(self, trozos: list[Trozo], lote: int = 32) -> int:
        for inicio in range(0, len(trozos), lote):
            grupo = trozos[inicio:inicio + lote]
            self.coleccion.upsert(
                ids=[t.id for t in grupo], documents=[t.texto for t in grupo],
                embeddings=llm.embeddings([t.texto for t in grupo]),
                metadatas=[{"documento": t.documento, "seccion": t.seccion, **t.metadatos} for t in grupo])
        return self.coleccion.count()

    def _leer_trozos(self) -> list[Trozo]:
        datos = self.coleccion.get(include=["documents", "metadatas"])
        trozos = [Trozo(i, m["documento"], m["seccion"], texto, {k: v for k, v in m.items() if k not in ("documento", "seccion")})
                  for i, texto, m in zip(datos["ids"], datos["documents"], datos["metadatas"])]
        return sorted(trozos, key=lambda t: t.id)

    def buscar(self, pregunta: str, k: int = 3, tipo: str | None = None, fecha: str | None = None,
               fecha_automatica: bool = False) -> list[dict]:
        """Híbrida (BM25 + embeddings, RRF) con filtros opcionales por ``tipo`` y ``fecha``.

        ``fecha_automatica``: si la pregunta nombra una fecha con trozos indexados, filtra por ella.
        """
        if tipo and tipo not in TIPOS:
            raise ValueError(f"tipo debe ser uno de {TIPOS}")
        if fecha is None and fecha_automatica:
            detectada = fecha_en_pregunta(pregunta)
            if detectada and any(t.metadatos.get("fecha") == detectada for t in self.trozos):
                fecha = detectada
        filtros = [{c: v} for c, v in (("tipo", tipo), ("fecha", fecha)) if v]
        candidatos = [t for t in self.trozos
                      if (not tipo or t.metadatos.get("tipo") == tipo) and (not fecha or t.metadatos.get("fecha") == fecha)]
        if not candidatos:
            return []
        lexico = ranking_bm25(candidatos, pregunta, self.candidatos)
        try:
            vector = llm.embeddings(pregunta)
        except APIError:
            # Modo degradado (práctica 9): el servidor de embeddings no responde tras el timeout y los reintentos
            # del cliente OpenAI. BM25 no necesita servidor, así que se sigue buscando solo por palabras.
            semantico, modo = [], MODO_LEXICO
        else:
            parametros = {"query_embeddings": vector, "n_results": min(self.candidatos, len(candidatos))}
            if filtros:
                parametros["where"] = filtros[0] if len(filtros) == 1 else {"$and": filtros}
            semantico, modo = self.coleccion.query(**parametros)["ids"][0], MODO_HIBRIDO
        return [{"id": id_, "fuente": self.por_id[id_].documento, "seccion": self.por_id[id_].seccion,
                 "tipo": self.por_id[id_].metadatos.get("tipo"), "fecha": self.por_id[id_].metadatos.get("fecha"),
                 "puntuacion": round(p, 5), "texto": self.por_id[id_].texto, "modo": modo}
                for id_, p in fusion_rrf([semantico, lexico], self.k_rrf)[:k]]


def documento_completo(nombre: str) -> str:
    """Texto completo y saneado de un documento («small-to-big», ADR-001 revisada): se busca con trozos de
    500 caracteres, pero para resumir un acta o extraer sus acciones se pasa al modelo el acta entera."""
    for d in corpus():
        if d.nombre == nombre:
            return f"{d.titulo}\n\n{d.texto}"
    raise KeyError(nombre)


_INDICES: dict[bool, Indice] = {}


def indice() -> Indice:
    modo = llm.es_falso()
    if modo not in _INDICES:
        _INDICES[modo] = Indice()
    return _INDICES[modo]


def buscar(pregunta: str, k: int = 3, tipo: str | None = None, fecha: str | None = None) -> list[dict]:
    """Configuración ganadora (variante C): híbrida RRF k = 10 sobre trozos de 500 caracteres con el código
    en el título, y filtro automático por la fecha que cite la pregunta."""
    return indice().buscar(pregunta, k, tipo=tipo, fecha=fecha, fecha_automatica=True)


if __name__ == "__main__":
    if "--reindexar" in sys.argv:
        _INDICES[llm.es_falso()] = Indice(reindexar=True)
        print("Trozos indexados:", indice().coleccion.count())
    for p in sys.argv[1:] or ["¿Qué pasa con FARO-142?"]:
        if p.startswith("--"):
            continue
        print(f"\n### {p}")
        for r in buscar(p):
            print(f"{r['puntuacion']:.4f}  {r['fuente']} › {r['seccion']}")
