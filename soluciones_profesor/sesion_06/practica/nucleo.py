"""Práctica 6 · piezas comunes a los tres equipos.

Reutiliza el código de los ejercicios de la sesión (BM25, RRF y métricas del 2 y el 3, Chroma del 4)
y ``medir`` de la sesión 2 (con una copia propia si no está su solución). Las soluciones se cargan
por ruta con un nombre propio para no chocar con
los ficheros de ``ejercicios/`` que pytest pone antes en ``sys.path``.

``_ruta`` busca primero la solución publicada de la sesión y, si no está, el ejercicio de cada alumno
(así se usa el ejercicio 2 de la sesión 7, que lo completa cada uno).

Añade lo que la práctica necesita y los ejercicios no tenían:

* ``BuscadorSemantico`` con el modelo de embeddings como parámetro (para probar ``bge-m3`` sin tocar
  ``EMBED_MODEL``).
* ``BuscadorHibrido`` con ``k`` de RRF y número de candidatos configurables.
* ``ReordenadorLLM``: reordena los primeros candidatos de otro buscador con el modelo de chat.
* ``IndiceChroma``: colección persistente con la configuración ganadora y filtros por metadatos.

Mejoras del punto 10 del informe (pendiente para la sesión 7):

* ``deduplicar`` y ``max_por_documento``: como mucho N trozos de cada documento en el contexto.
* ``evaluar`` mide también Hit@3 **por trozo** (lo que de verdad recibe el modelo con ``k=3``).
* ``ReordenadorSelectivo``: solo reordena con el LLM cuando BM25 y la semántica no coinciden.
* La abstención en la generación está en ``generacion.py``.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import re
import sys
import time
from pathlib import Path
from typing import Any, Callable

import numpy as np

RAIZ = Path(__file__).resolve().parents[3]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from comun import llm  # noqa: E402
from comun.documentos import Trozo  # noqa: E402

RUTA_CHROMA = RAIZ / "indices" / "chroma_practica6"
# Resultados de comparar.py y generacion.py. En la copia publicada (``soluciones_profesor``) van a
# ``salidas/``, que Git ignora, para no modificar los JSON de referencia que vienen con la solución.
PUBLICADA = "soluciones_profesor" in Path(__file__).resolve().parts


def carpeta_resultados(equipo: str) -> Path:
    carpeta = RAIZ / "salidas" / "practica6" / equipo if PUBLICADA else Path(__file__).resolve().parent / equipo / "docs"
    carpeta.mkdir(parents=True, exist_ok=True)
    return carpeta
CACHE_EMBEDDINGS = RAIZ / "indices" / "cache_practica6"


def _cargar(nombre: str, ruta: Path):
    if nombre in sys.modules:
        return sys.modules[nombre]
    especificacion = importlib.util.spec_from_file_location(nombre, ruta)
    modulo = importlib.util.module_from_spec(especificacion)
    sys.modules[nombre] = modulo
    especificacion.loader.exec_module(modulo)
    return modulo


def _ruta(sesion: str, fichero: str, ejercicios: bool = True) -> Path:
    """Primera copia de ``fichero``: la solución de la sesión y, si ``ejercicios``, el ejercicio del alumno."""
    carpetas = [RAIZ / sesion / "soluciones", RAIZ / "soluciones_profesor" / sesion[:9]]
    for carpeta in carpetas + ([RAIZ / sesion / "ejercicios"] if ejercicios else []):
        ruta = carpeta / fichero
        if ruta.is_file():
            return ruta
    raise FileNotFoundError(f"No encuentro {fichero} en {sesion}")


ej2 = _cargar("practica6_s06_ej2", _ruta("sesion_06_embeddings_busqueda", "s06_ej2_busqueda.py"))
ej3 = _cargar("practica6_s06_ej3", _ruta("sesion_06_embeddings_busqueda", "s06_ej3_metricas.py"))
ej4 = _cargar("practica6_s06_ej4", _ruta("sesion_06_embeddings_busqueda", "s06_ej4_chroma.py"))
try:
    medir = _cargar("practica6_s02_ej2", _ruta("sesion_02_ia_responsable_genai", "s02_ej2_primeras_llamadas.py",
                                               ejercicios=False)).medir
except FileNotFoundError:  # sin la solución de la sesión 2: el mismo cronómetro, para no depender del ejercicio
    def medir(funcion: Callable[..., Any], *args: Any, **kwargs: Any) -> tuple[Any, float]:
        """Ejecuta ``funcion`` y devuelve ``(resultado, segundos)`` medidos con ``time.perf_counter``."""
        inicio = time.perf_counter()
        return funcion(*args, **kwargs), time.perf_counter() - inicio

tokenizar = ej2.tokenizar
BuscadorBM25 = ej2.BuscadorBM25
fusion_rrf = ej2.fusion_rrf
acierto_en_k = ej3.acierto_en_k
rango_reciproco = ej3.rango_reciproco

Resultado = list[tuple[Trozo, float]]


# ---------------------------------------------------------------- corpus
TIPO_DOCUMENTO = {
    "01": "general", "02": "politica", "03": "politica", "04": "guia", "05": "arquitectura", "06": "politica",
    "07": "catalogo", "08": "procedimiento", "09": "metodologia", "10": "procedimiento", "11": "politica",
    "12": "general",
}


def anadir_al_prefijo(trozo: Trozo, identificador: str) -> None:
    """``Título — Sección`` → ``Título (identificador) — Sección`` en la primera línea del trozo.

    ``cargar_trozos`` quita el front matter, así que el código del documento (``ATL-DES-004``) solo
    queda en los metadatos y ningún buscador lo ve. Con esto vuelve a estar en el texto indexado.
    """
    cabecera, _, resto = trozo.texto.partition("\n")
    titulo, separador, seccion = cabecera.partition(" — ")
    trozo.texto = f"{titulo} ({identificador}){separador}{seccion}\n{resto}"


def corpus_general(max_caracteres: int = 1500, prefijo_con_codigo: bool = False) -> list[Trozo]:
    """Los 12 documentos generales troceados por secciones, con ``tipo`` y clasificación en metadatos.

    La política ATL-SEG-002 dice que lo que no está etiquetado se trata como Interno.
    """
    from comun.documentos import cargar_trozos

    trozos = cargar_trozos(max_caracteres=max_caracteres)
    for t in trozos:
        t.metadatos = {"clasificacion": "Interno", **t.metadatos, "tipo": TIPO_DOCUMENTO.get(t.documento[:2], "general")}
        if prefijo_con_codigo and t.metadatos.get("codigo"):
            anadir_al_prefijo(t, t.metadatos["codigo"])
    return trozos


# ---------------------------------------------------------------- buscadores
def vectores(textos: list[str], modelo: str | None = None) -> np.ndarray:
    """Embeddings normalizados. Con el modelo real se guardan en caché por huella de modelo y textos."""
    modelo = modelo or llm.MODELO_EMBEDDINGS
    cache = None
    if not llm.es_falso():
        huella = hashlib.sha256((modelo + "\x00".join(textos)).encode()).hexdigest()[:16]
        cache = CACHE_EMBEDDINGS / f"{modelo.replace(':', '_')}_{huella}.json"
    if cache and cache.exists():
        datos = json.loads(cache.read_text(encoding="utf-8"))
    else:
        datos = llm.embeddings(textos, modelo=modelo) if textos else []
        if cache:
            cache.parent.mkdir(parents=True, exist_ok=True)
            cache.write_text(json.dumps(datos), encoding="utf-8")
    matriz = np.array(datos, dtype=float)
    if matriz.size:
        matriz /= np.linalg.norm(matriz, axis=1, keepdims=True)
    return matriz


class BuscadorSemantico:
    """Como el del ejercicio 2, pero con el modelo de embeddings como parámetro."""

    def __init__(self, trozos: list[Trozo], modelo: str | None = None) -> None:
        self.trozos, self.modelo = trozos, modelo or llm.MODELO_EMBEDDINGS
        self.matriz = vectores([t.texto for t in trozos], self.modelo)

    def puntuar(self, consulta: str) -> np.ndarray:
        v = np.array(llm.embeddings(consulta, modelo=self.modelo)[0], dtype=float)
        return self.matriz @ (v / (np.linalg.norm(v) or 1.0))

    def buscar(self, consulta: str, k: int = 5) -> Resultado:
        puntuaciones = self.puntuar(consulta)
        orden = np.argsort(-puntuaciones, kind="stable")[:k]
        return [(self.trozos[i], float(puntuaciones[i])) for i in orden]


class BuscadorHibrido:
    """RRF de BM25 y semántica con ``k_rrf`` y ``candidatos`` configurables (el del ejercicio 2 fija k=60)."""

    def __init__(self, lexico, semantico, candidatos: int = 20, k_rrf: int = 60) -> None:
        self.lexico, self.semantico, self.candidatos, self.k_rrf = lexico, semantico, candidatos, k_rrf
        self.por_id = {t.id: t for t in lexico.trozos}

    def buscar(self, consulta: str, k: int = 5) -> Resultado:
        lexicos = [t.id for t, _ in self.lexico.buscar(consulta, self.candidatos)]
        semanticos = [t.id for t, _ in self.semantico.buscar(consulta, self.candidatos)]
        return [(self.por_id[i], p) for i, p in fusion_rrf([lexicos, semanticos], self.k_rrf)[:k]]


PROMPT_REORDENAR = """Ordena los fragmentos según lo bien que responden a la pregunta, del más útil al menos útil.
Devuelve SOLO un objeto JSON {{"orden": [números de fragmento]}} con todos los números.

Pregunta: {pregunta}

{fragmentos}"""


class ReordenadorLLM:
    """Recupera ``candidatos`` con ``base`` y pide al modelo de chat que los reordene.

    Si la respuesta no se puede interpretar, conserva el orden de ``base`` (degradación segura).
    """

    def __init__(self, base, candidatos: int = 8, modelo: str | None = None, max_caracteres: int = 600) -> None:
        self.base, self.candidatos, self.modelo, self.max_caracteres = base, candidatos, modelo, max_caracteres

    def buscar(self, consulta: str, k: int = 5) -> Resultado:
        previos = self.base.buscar(consulta, self.candidatos)
        fragmentos = "\n\n".join(f"[{n}] {t.referencia}\n{t.texto[: self.max_caracteres]}"
                                 for n, (t, _) in enumerate(previos, 1))
        try:
            texto = llm.chat(PROMPT_REORDENAR.format(pregunta=consulta, fragmentos=fragmentos),
                             modelo=self.modelo, temperatura=0)
            orden = [int(n) for n in llm.extraer_json(texto)["orden"]]
        except Exception:  # noqa: BLE001 - cualquier fallo del modelo deja el orden original
            orden = []
        vistos = [n for i, n in enumerate(orden) if 1 <= n <= len(previos) and n not in orden[:i]]
        vistos += [n for n in range(1, len(previos) + 1) if n not in vistos]
        return [(previos[n - 1][0], 1.0 / (posicion + 1)) for posicion, n in enumerate(vistos)][:k]


class ReordenadorSelectivo:
    """Reordena con el LLM solo las preguntas **ambiguas**; el resto sale de la híbrida sin coste extra.

    Una pregunta es ambigua cuando BM25 y la semántica ponen primero documentos distintos: las dos
    señales no se ponen de acuerdo y la fusión RRF tiene que desempatar a ciegas. ``reordenadas``
    cuenta cuántas consultas han pasado por el LLM.
    """

    def __init__(self, hibrido: BuscadorHibrido, reordenador: ReordenadorLLM) -> None:
        self.hibrido, self.reordenador, self.reordenadas = hibrido, reordenador, 0

    def es_ambigua(self, consulta: str) -> bool:
        lexico = self.hibrido.lexico.buscar(consulta, 1)
        semantico = self.hibrido.semantico.buscar(consulta, 1)
        return bool(lexico and semantico) and lexico[0][0].documento != semantico[0][0].documento

    def buscar(self, consulta: str, k: int = 5) -> Resultado:
        if self.es_ambigua(consulta):
            self.reordenadas += 1
            return self.reordenador.buscar(consulta, k)
        return self.hibrido.buscar(consulta, k)


class Deduplicado:
    """Envuelve un buscador y deduplica su ranking (para medir el efecto en la comparativa)."""

    def __init__(self, base, max_por_documento: int = 1, profundidad: int = 30) -> None:
        self.base, self.max_por_documento, self.profundidad = base, max_por_documento, profundidad

    def buscar(self, consulta: str, k: int = 5) -> Resultado:
        return deduplicar(self.base.buscar(consulta, max(k, self.profundidad)), self.max_por_documento)[:k]


def deduplicar(resultado: Resultado, max_por_documento: int = 1) -> Resultado:
    """Conserva como mucho ``max_por_documento`` trozos de cada documento, en el orden del ranking.

    Con ``k=3`` y dos trozos de la misma política delante, la fuente correcta se quedaba fuera del
    contexto aunque fuera el tercer **documento** (E3-R09). Deduplicar libera esos huecos.
    """
    cuenta: dict[str, int] = {}
    salida = []
    for t, p in resultado:
        if cuenta.get(t.documento, 0) < max_por_documento:
            cuenta[t.documento] = cuenta.get(t.documento, 0) + 1
            salida.append((t, p))
    return salida


# ---------------------------------------------------------------- evaluación
def cargar_preguntas(ruta: Path) -> list[dict]:
    """Todas las preguntas, también las de ``fuente`` null (el ``cargar_preguntas`` del ej. 3 las quita)."""
    return [json.loads(l) for l in Path(ruta).read_text(encoding="utf-8").splitlines() if l.strip()]


def documentos_unicos(resultado: Resultado) -> list[str]:
    """Documentos del ranking sin repetir: hit@k y MRR se miden por documento, como en el ejercicio 3."""
    vistos: list[str] = []
    for t, _ in resultado:
        if t.documento not in vistos:
            vistos.append(t.documento)
    return vistos


def evaluar(buscar: Callable[[str, int], Resultado], preguntas: list[dict], profundidad: int = 10) -> dict:
    """Hit@1, Hit@3, MRR y latencia media (con ``medir``) sobre las preguntas con fuente.

    Para las preguntas sin fuente se guarda la puntuación del primer resultado: sirve para ver si un
    umbral permitiría abstenerse. Devuelve también los tres primeros documentos de cada pregunta.

    ``hit@3_trozo`` cuenta si la fuente está en los tres primeros **trozos** (sin deduplicar): es lo
    que llega al modelo con ``buscar(k=3)``. Si es menor que ``hit@3``, hay trozos repetidos de otro
    documento ocupando el contexto.
    """
    filas, tiempos = [], []
    for p in preguntas:
        resultado, segundos = medir(buscar, p["pregunta"], profundidad)
        tiempos.append(segundos)
        documentos = documentos_unicos(resultado)
        fila = {"id": p["id"], "tipo": p.get("tipo", ""), "fuente": p.get("fuente"), "top3": documentos[:3],
                "puntuacion_top1": round(resultado[0][1], 4) if resultado else None}
        if p.get("fuente"):
            fila.update(hit1=acierto_en_k(documentos, p["fuente"], 1), hit3=acierto_en_k(documentos, p["fuente"], 3),
                        hit3_trozo=p["fuente"] in [t.documento for t, _ in resultado[:3]],
                        rr=round(rango_reciproco(documentos, p["fuente"]), 3))
        filas.append(fila)
    con_fuente = [f for f in filas if f["fuente"]]
    n = len(con_fuente) or 1
    return {
        "hit@1": round(sum(f["hit1"] for f in con_fuente) / n, 3),
        "hit@3": round(sum(f["hit3"] for f in con_fuente) / n, 3),
        "hit@3_trozo": round(sum(f["hit3_trozo"] for f in con_fuente) / n, 3),
        "mrr": round(sum(f["rr"] for f in con_fuente) / n, 3),
        "fallos_hit1": [f["id"] for f in con_fuente if not f["hit1"]],
        "fallos_hit3": [f["id"] for f in con_fuente if not f["hit3"]],
        "latencia_ms": round(1000 * sum(tiempos) / (len(tiempos) or 1), 2),
        "filas": filas,
    }


def tabla(resultados: dict[str, dict]) -> str:
    filas = ["| Configuración | Hit@1 | Hit@3 | Hit@3 por trozo | MRR | Fallos (no está en top 3) | Fallos solo en top 1 | Latencia media |",
             "| --- | ---: | ---: | ---: | ---: | --- | --- | ---: |"]
    for nombre, r in resultados.items():
        solo1 = [i for i in r["fallos_hit1"] if i not in r["fallos_hit3"]]
        filas.append(f"| {nombre} | {r['hit@1']:.3f} | {r['hit@3']:.3f} | {r['hit@3_trozo']:.3f} | {r['mrr']:.3f} | "
                     f"{', '.join(r['fallos_hit3']) or '—'} | {', '.join(solo1) or '—'} | {r['latencia_ms']:.1f} ms |")
    return "\n".join(filas)


# ---------------------------------------------------------------- Chroma
def _sanear(metadatos: dict[str, Any]) -> dict[str, Any]:
    """Chroma solo admite str, int, float y bool en los metadatos."""
    return {k: v for k, v in metadatos.items() if isinstance(v, (str, int, float, bool))}


class IndiceChroma:
    """Colección Chroma persistente del equipo con la configuración ganadora.

    * ``estrategia="semantica"``: consulta directa a Chroma con el filtro ``where``.
    * ``estrategia="hibrida"``: semántica en Chroma + BM25 sobre los trozos que cumplen el filtro
      (leídos de la propia colección, no de disco), fusionados con RRF.

    El filtro se aplica **antes** de recuperar en las dos ramas: un trozo excluido nunca llega al ranking.
    """

    def __init__(self, nombre: str, ruta: Path | str = RUTA_CHROMA, modelo: str | None = None,
                 estrategia: str = "hibrida", candidatos: int = 20, k_rrf: int = 60) -> None:
        self.modelo = modelo or llm.MODELO_EMBEDDINGS
        sufijo = "falso" if llm.es_falso() else re.sub(r"[^a-z0-9]+", "-", self.modelo.lower()).strip("-")
        self.coleccion = ej4.crear_coleccion(ruta, f"{nombre}-{sufijo}")
        self.estrategia, self.candidatos, self.k_rrf = estrategia, candidatos, k_rrf
        self._bm25: dict[str, tuple[Any, dict[str, Trozo]]] = {}

    def indexar(self, trozos: list[Trozo], lote: int = 64) -> int:
        """``upsert`` idempotente; además borra los ids que ya no existen (documentos retirados)."""
        ids = {t.id for t in trozos}
        sobrantes = [i for i in self.coleccion.get(include=[])["ids"] if i not in ids]
        if sobrantes:
            self.coleccion.delete(ids=sobrantes)
        for i in range(0, len(trozos), lote):
            grupo = trozos[i:i + lote]
            self.coleccion.upsert(
                ids=[t.id for t in grupo], documents=[t.texto for t in grupo],
                embeddings=llm.embeddings([t.texto for t in grupo], modelo=self.modelo),
                metadatas=[_sanear({"documento": t.documento, "seccion": t.seccion, **t.metadatos}) for t in grupo],
            )
        self._bm25.clear()
        return self.coleccion.count()

    def sincronizar(self, trozos: list[Trozo]) -> bool:
        """Reindexa solo si el corpus cambió (huella de ids, textos y metadatos guardada en la colección).

        Devuelve True si ha tenido que reindexar. Así la segunda ejecución no recalcula embeddings.
        """
        huella = hashlib.sha256(json.dumps([[t.id, t.texto, _sanear(t.metadatos)] for t in trozos],
                                           sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]
        if (self.coleccion.metadata or {}).get("huella") == huella and self.coleccion.count() == len(trozos):
            return False
        self.indexar(trozos)
        self.coleccion.modify(metadata={"huella": huella})
        return True

    def _semantica(self, pregunta: str, n: int, where: dict | None) -> Resultado:
        r = self.coleccion.query(query_embeddings=llm.embeddings(pregunta, modelo=self.modelo),
                                 n_results=n, where=where)
        return [(Trozo(i, m["documento"], m["seccion"], texto, {k: v for k, v in m.items() if k not in ("documento", "seccion")}),
                 round(1 - d, 4))
                for i, d, texto, m in zip(r["ids"][0], r["distances"][0], r["documents"][0], r["metadatas"][0])]

    def _lexico(self, where: dict | None):
        clave = json.dumps(where, sort_keys=True)
        if clave not in self._bm25:
            datos = self.coleccion.get(where=where, include=["documents", "metadatas"])
            trozos = [Trozo(i, m["documento"], m["seccion"], texto, {k: v for k, v in m.items() if k not in ("documento", "seccion")})
                      for i, texto, m in zip(datos["ids"], datos["documents"], datos["metadatas"])]
            self._bm25[clave] = (BuscadorBM25(trozos) if trozos else None, {t.id: t for t in trozos})
        return self._bm25[clave]

    def buscar(self, pregunta: str, k: int = 3, where: dict | None = None,
               max_por_documento: int | None = None) -> Resultado:
        """``max_por_documento``: si se da, deduplica el ranking completo de candidatos antes de cortar en ``k``."""
        bm25, por_id = self._lexico(where)
        if not por_id:
            return []
        n = min(max(self.candidatos, k), len(por_id))
        semanticos = self._semantica(pregunta, n, where)
        if self.estrategia == "semantica":
            ranking = semanticos
        else:
            lexicos = [t.id for t, _ in bm25.buscar(pregunta, n)]
            ranking = [(por_id[i], p) for i, p in fusion_rrf([lexicos, [t.id for t, _ in semanticos]], self.k_rrf)]
        if max_por_documento:
            ranking = deduplicar(ranking, max_por_documento)
        return ranking[:k]


def combinar(*condiciones: dict | None) -> dict | None:
    """Une condiciones ``where`` de Chroma con ``$and`` (Chroma exige ``$and`` con más de una clave)."""
    partes = [c for c in condiciones if c]
    if not partes:
        return None
    return partes[0] if len(partes) == 1 else {"$and": partes}


def como_diccionarios(resultado: Resultado) -> list[dict]:
    return [{"id": t.id, "documento": t.documento, "seccion": t.seccion, "referencia": t.referencia,
             "puntuacion": round(p, 4), "texto": t.texto, "metadatos": t.metadatos} for t, p in resultado]
