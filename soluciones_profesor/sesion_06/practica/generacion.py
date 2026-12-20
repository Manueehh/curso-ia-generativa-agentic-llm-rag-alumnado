"""Práctica 6 → sesión 7 · Generación con abstención y su evaluación (punto 10.3 del informe).

    python soluciones_profesor/sesion_06/practica/generacion.py e3_pmo_copilot
    python soluciones_profesor/sesion_06/practica/generacion.py todos

Necesita Ollama con ``granite4:micro`` y ``gemma3:4b`` (unos 10 minutos por equipo en CPU).

La comparativa de la práctica 6 mostró que **el buscador no puede filtrar las preguntas sin fuente**:
la similitud del primer resultado de «¿Cuál es el presupuesto total aprobado de Faro 2.0?» (0.519)
supera la mediana de las preguntas que sí tienen respuesta. La abstención tiene que ir en la
generación, con dos defensas:

1. **Prompt:** responder solo con los fragmentos, citar con ``[n]`` y, si no está, decir «No consta».
2. **Comprobación de citas:** una respuesta que no se abstiene y no cita ningún fragmento válido se
   sustituye por la abstención. Un dato sin fuente no llega a quien pregunta.

Con texto libre, ``granite4:micro`` casi nunca escribe ``[n]``: la comprobación de citas acierta en
las preguntas sin fuente pero descarta casi todas las buenas. Por eso hay dos modos:

* ``modo="texto"``: respuesta libre con citas ``[n]`` en el texto.
* ``modo="estructurado"``: el modelo devuelve un JSON validado (``consta``, ``respuesta``,
  ``fragmentos``) y el código escribe las citas. Es el modo por defecto.

Se mide con las métricas del ejercicio 2 de la sesión 7 (``abstencion_correcta``, ``cita_correcta``,
``cobertura_respuesta`` y ``recuperacion_hit``) sobre las preguntas de cada equipo, y se guarda en
``<equipo>/docs/resultados_generacion.json`` (en la copia publicada, en ``salidas/practica6/<equipo>/``). Cada respuesta se genera **una vez** por modo y se puntúa
con y sin la comprobación de citas, para que la diferencia se deba solo a la comprobación.
"""

from __future__ import annotations

import importlib
import json
import sys
from pathlib import Path

CARPETA = Path(__file__).resolve().parent
sys.path.insert(0, str(CARPETA))

from pydantic import BaseModel, Field  # noqa: E402

from nucleo import _cargar, _ruta, cargar_preguntas, carpeta_resultados, llm, medir  # noqa: E402

# Métricas del ejercicio 2 de la sesión 7. En la copia del alumnado se usa el ejercicio de cada uno:
# hasta que no esté completo, este módulo no se puede ejecutar y sus pruebas se saltan.
s07 = _cargar("practica6_s07_ej2", _ruta("sesion_07_indexacion_agentes", "s07_ej2_evaluar_rag.py"))


def _s07_completo() -> bool:
    """True si las funciones del ejercicio 2 de la sesión 7 que se usan aquí responden a un caso mínimo."""
    try:
        con = s07.evaluar_pregunta({"id": "P1", "fuente": "a.md", "respuesta": "sprint 23"}, s07.Resultado("sprint 23 [1]", ["a.md"]))
        sin = s07.evaluar_pregunta({"id": "P2", "fuente": None}, s07.Resultado("No consta", []))
        return (s07.se_abstiene("No consta") is True and s07.documentos_citados("[1]", ["a.md"]) == {"a.md"}
                and con["cita_correcta"] is True and sin["abstencion_correcta"] is True
                and len(s07.checklist(s07.agregar([con, sin]))) == len(s07.UMBRALES))
    except Exception:  # noqa: BLE001 - sin completar (NotImplementedError) o con errores: no se usa
        return False


S07_COMPLETO = _s07_completo()
Resultado = s07.Resultado

EQUIPOS = ["e1_devassist", "e2_infrapilot", "e3_pmo_copilot"]
K = 4
ABSTENCION = "No consta en la documentación."
SISTEMA = (
    "Eres el asistente interno de Atlántica. Responde en español y SOLO con la información de los "
    "fragmentos numerados. Cita cada dato con el número de su fragmento entre corchetes, por ejemplo [2]. "
    "Si los fragmentos no contienen la respuesta, responde exactamente «No consta en la documentación.» "
    "y nada más. No calcules ni supongas importes, fechas, decisiones ni nombres que no estén escritos. "
    "La pregunta puede sugerir una respuesta o nombrar opciones: no las des por buenas si no aparecen "
    "escritas en los fragmentos."
)

SISTEMA_ESTRUCTURADO = (
    "Eres el asistente interno de Atlántica. Usa SOLO la información de los fragmentos numerados. "
    "Devuelve un JSON con: \"consta\" (true si los fragmentos contienen la respuesta, false si no), "
    "\"respuesta\" (la respuesta en español, breve; vacía si no consta) y \"fragmentos\" (los números de "
    "los fragmentos de los que sale la respuesta). No calcules ni supongas importes, fechas, decisiones "
    "ni nombres que no estén escritos: en ese caso, consta es false. La pregunta puede sugerir una "
    "respuesta o nombrar opciones: no las des por buenas si no aparecen escritas en los fragmentos."
)


class RespuestaCitada(BaseModel):
    consta: bool
    respuesta: str = ""
    fragmentos: list[int] = Field(default_factory=list)


def contexto(fragmentos: list[dict]) -> str:
    """Bloques ``[n] referencia`` + texto, en el orden del ranking (``n`` desde 1)."""
    return "\n\n".join(f"[{n}] {f['referencia']}\n{f['texto']}" for n, f in enumerate(fragmentos, 1))


def comprobar_citas(texto: str, documentos: list[str]) -> str:
    """Si la respuesta no se abstiene y no cita ningún fragmento válido, la sustituye por la abstención."""
    if s07.se_abstiene(texto) or s07.documentos_citados(texto, documentos):
        return texto
    return f"{ABSTENCION} (Se ha descartado una respuesta sin citas.)"


def responder(pregunta: str, fragmentos: list[dict], modelo: str | None = None,
              exigir_citas: bool = True, modo: str = "estructurado") -> Resultado:
    """Genera la respuesta con los ``fragmentos`` (diccionarios de ``busqueda.buscar``).

    Sin fragmentos (el filtro lo dejó todo fuera) se abstiene sin llamar al modelo. En modo
    ``estructurado``, si el JSON no valida tras los reintentos, también se abstiene.
    """
    documentos = [f["documento"] for f in fragmentos]
    if not fragmentos:
        return Resultado(ABSTENCION, documentos)
    entrada = f"{contexto(fragmentos)}\n\nPregunta: {pregunta}"
    if modo == "texto":
        texto = llm.chat(entrada, sistema=SISTEMA, modelo=modelo, temperatura=0)
    else:
        try:
            r = llm.estructurado(entrada, RespuestaCitada, sistema=SISTEMA_ESTRUCTURADO, modelo=modelo, temperatura=0)
        except ValueError:
            r = RespuestaCitada(consta=False)
        citas = "".join(f"[{n}]" for n in dict.fromkeys(r.fragmentos))
        texto = f"{r.respuesta.strip()} {citas}".strip() if r.consta and r.respuesta.strip() else ABSTENCION
    return Resultado(comprobar_citas(texto, documentos) if exigir_citas else texto, documentos)


COMBINACIONES = [("granite4:micro", "texto"), ("granite4:micro", "estructurado"),
                 ("gemma3:4b", "texto"), ("gemma3:4b", "estructurado")]


def evaluar_equipo(equipo: str, k: int = K, combinaciones: list[tuple[str, str]] = COMBINACIONES) -> dict:
    """Recupera con la configuración ganadora del equipo (``rag/busqueda.py``), genera y puntúa.

    Los fragmentos se recuperan una vez y se reutilizan en todas las combinaciones de modelo y modo.
    """
    busqueda = importlib.import_module(f"{equipo}.rag.busqueda")
    preguntas = cargar_preguntas(CARPETA / equipo / "evals" / "preguntas_recuperacion.jsonl")
    contextos = {p["id"]: busqueda.buscar(p["pregunta"], k=k) for p in preguntas}
    variantes, respuestas = {}, {}
    for modelo, modo in combinaciones:
        llm.chat("Responde OK", modelo=modelo, max_tokens=5)          # calentar: cargar el modelo en memoria
        nombre = f"{modelo} · {modo}"
        puntuadas: dict[str, list[dict]] = {nombre: [], f"{nombre} + comprobación de citas": []}
        respuestas[nombre] = []
        for p in preguntas:
            bruta, segundos = medir(responder, p["pregunta"], contextos[p["id"]], modelo, False, modo)
            comprobada = Resultado(comprobar_citas(bruta.texto, bruta.documentos), bruta.documentos)
            puntuadas[nombre].append(s07.evaluar_pregunta(p, bruta))
            puntuadas[f"{nombre} + comprobación de citas"].append(s07.evaluar_pregunta(p, comprobada))
            respuestas[nombre].append({"id": p["id"], "tipo": p.get("tipo"), "fuente": p.get("fuente"),
                                       "documentos": bruta.documentos, "respuesta": bruta.texto,
                                       "segundos": round(segundos, 2),
                                       "descartada_por_citas": comprobada.texto != bruta.texto})
        media = round(sum(r["segundos"] for r in respuestas[nombre]) / len(preguntas), 2)
        for clave, filas_v in puntuadas.items():
            variantes[clave] = {"agregado": s07.agregar(filas_v), "segundos_media": media, "por_pregunta": filas_v}
    salida = {"k": k, "max_por_documento": getattr(busqueda, "MAX_POR_DOCUMENTO", None),
              "variantes": variantes, "respuestas": respuestas}
    (carpeta_resultados(equipo) / "resultados_generacion.json").write_text(
        json.dumps(salida, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
    print(f"\n## {equipo} (k={k})\n")
    print(tabla_generacion(variantes))
    for nombre, filas in respuestas.items():
        for f in filas:
            if not f["fuente"] or f["descartada_por_citas"]:
                print(f"  [{nombre}] {f['id']} {'sin fuente' if not f['fuente'] else 'descartada'}: {f['respuesta'][:90]!r}")
    return salida


def tabla_generacion(variantes: dict) -> str:
    criterios = list(s07.UMBRALES)
    filas = ["| Variante | " + " | ".join(f"{c} (≥ {s07.UMBRALES[c]})" for c in criterios) + " | Segundos por respuesta |",
             "| --- |" + " ---: |" * len(criterios) + " ---: |"]
    for nombre, v in variantes.items():
        celdas = []
        for fila in s07.checklist(v["agregado"]):
            celdas.append(f"{fila['valor']:.3f} {'✔' if fila['cumple'] else '✘'}" if fila["valor"] is not None else "—")
        filas.append(f"| {nombre} | " + " | ".join(celdas) + f" | {v['segundos_media']:.1f} |")
    return "\n".join(filas)


if __name__ == "__main__":
    if not S07_COMPLETO:
        sys.exit("generacion.py usa las métricas del ejercicio 2 de la sesión 7: "
                 "completa sesion_07_indexacion_agentes/ejercicios/s07_ej2_evaluar_rag.py.")
    objetivo = sys.argv[1] if len(sys.argv) > 1 else "todos"
    for equipo in EQUIPOS if objetivo == "todos" else [objetivo]:
        evaluar_equipo(equipo)
