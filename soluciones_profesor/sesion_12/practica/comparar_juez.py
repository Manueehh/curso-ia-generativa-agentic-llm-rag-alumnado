"""Re-evalúa en modo SOLO LECTURA los 15 documentos ya generados en ``salidas/`` con otro modelo juez.

No modifica ningún documento de ``salidas/``, ningún ``validacion.json`` ni ningún
``informe_validacion.md`` existente. Guarda la comparativa únicamente en ficheros nuevos:

- ``comparativa_juez_<modelo>.json``
- ``COMPARATIVA_JUEZ.md``

Uso:
    python -m soluciones_profesor.sesion_12.practica.comparar_juez [gemma3:4b]
"""

from __future__ import annotations

import json
import sys
import time
import urllib.request
from pathlib import Path
from typing import Any

from pydantic import ValidationError

from comun import llm

from .e1_devassist.documental import pipeline as p1
from .e2_infrapilot.documental import pipeline as p2
from .e3_pmo_copilot.documental import pipeline as p3
from .nucleo import BASE_PRACTICA, SISTEMA_JUEZ, JuicioRubrica

MODELO_POR_DEFECTO = "gemma3:4b"
OLLAMA_CHAT = "http://localhost:11434/api/chat"
CONTEXTO_JUEZ = 16384


def juzgar_via_ollama(documento: str, datos_origen: str, rubrica: str, modelo: str, reintentos: int = 2) -> JuicioRubrica:
    """Llama a Ollama ``/api/chat`` con ``num_ctx=16384`` y esquema JSON Pydantic (sin tocar ``nucleo.py``)."""
    prompt = (
        f"Rúbrica (puntúa cada criterio de 0 a 2):\n{rubrica}\n\n"
        f"Datos de origen verificados:\n{datos_origen}\n\n"
        f"Documento a evaluar:\n{documento}\n\n"
        "Evalúa C1, C2, C3 y C4 con 0, 1 o 2 y marca cumple=true solo si ningún criterio vale 0 "
        "y el documento es fiel a los datos de origen."
    )
    mensajes = [
        {"role": "system", "content": SISTEMA_JUEZ},
        {"role": "user", "content": prompt},
    ]
    esquema = JuicioRubrica.model_json_schema()
    ultimo_error: Exception | None = None
    for _ in range(reintentos + 1):
        cuerpo: dict[str, Any] = {
            "model": modelo,
            "messages": mensajes,
            "stream": False,
            "format": esquema,
            "options": {"temperature": 0.0, "num_ctx": CONTEXTO_JUEZ},
        }
        if modelo.startswith("qwen3"):
            cuerpo["think"] = False
        peticion = urllib.request.Request(
            OLLAMA_CHAT,
            json.dumps(cuerpo).encode("utf-8"),
            {"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(peticion, timeout=300) as resp:
            datos = json.loads(resp.read().decode("utf-8"))
        texto = (datos.get("message", {}).get("content") or "").strip()
        try:
            return JuicioRubrica.model_validate(llm.extraer_json(texto))
        except (ValueError, ValidationError) as error:
            ultimo_error = error
            mensajes.append({"role": "assistant", "content": texto})
            mensajes.append({"role": "user", "content": f"JSON inválido: {error}. Devuelve solo el JSON corregido."})
    raise ValueError(f"{modelo} no devolvió JSON válido: {ultimo_error}")

# Notas del equipo documentadas en los tres docs/informe_validacion.md (sin modificarlos).
NOTAS_EQUIPO: dict[str, dict[str, Any]] = {
    "DEV-01_tarifas_calculo": {"total": 6, "detalle": [1, 2, 1, 2]},
    "DEV-02_tarifas_descuentos": {"total": 6, "detalle": [2, 2, 0, 2]},
    "DEV-03_envios_resumen": {"total": 5, "detalle": [1, 2, 0, 2]},
    "DEV-04_validacion_clientes": {"total": 7, "detalle": [2, 2, 1, 2]},
    "DEV-05_facturacion_recargos": {"total": 7, "detalle": [2, 2, 1, 2]},
    "INF-01_faro_pre": {"total": 6, "detalle": [2, 1, 2, 1]},
    "INF-02_faro_pro": {"total": 6, "detalle": [2, 2, 1, 1]},
    "INF-04_puerto_pro": {"total": 7, "detalle": [2, 2, 2, 1]},
    "INF-06_faro_pre": {"total": 6, "detalle": [2, 2, 1, 1]},
    "INF-08_faro_pre": {"total": 7, "detalle": [2, 2, 2, 1]},
    "PMO-01_11-03": {"total": 5, "detalle": [1, 2, 1, 1]},
    "PMO-02_11-10": {"total": 5, "detalle": [2, 2, 0, 1]},
    "PMO-03_11-17": {"total": 6, "detalle": [1, 2, 1, 2]},
    "PMO-04_11-24": {"total": 5, "detalle": [1, 2, 1, 1]},
    "PMO-05_12-01": {"total": 4, "detalle": [1, 2, 0, 1]},
}


def construir_datos_origen(equipo: str, doc_info: dict[str, Any], meta_json: dict[str, Any]) -> str:
    """Reconstruye los datos de origen verificados sin volver a llamar a ningún LLM ni reescribir nada."""
    doc_id = doc_info["doc_id"]
    if equipo == "e1_devassist":
        entrada = next(e for e in p1.ENTRADAS_R1 if e.doc_id == doc_id)
        datos = p1.preparar_datos(entrada)
        return p1.datos_para_juez(datos)

    if equipo == "e2_infrapilot":
        pet_id = doc_info["peticion_id"]
        entrada = next(p for p in p2.cargar_peticiones() if p["id"] == pet_id)
        trazas = "\n".join(f"- {r['dato']}: {r['valor']} ({r['herramienta']})" for r in meta_json["trazabilidad"])
        return (
            f"Petición original ({pet_id}, solicitante {entrada['solicitante']}): {entrada['texto']}\n"
            f"Resultado validar_peticion: conforme={doc_info['conforme']}, requiere_cab={doc_info['requiere_cab']}\n"
            f"Coste mensual estimado: {doc_info['coste_total']} EUR/mes\n"
            f"Terraform esperado: {'sí (conforme)' if doc_info['conforme'] else 'NO (bloqueado por incumplimiento)'}\n"
            f"Avisos de normalización/extracción: {doc_info['avisos_extraccion']}\n"
            f"Datos trazables verificados:\n{trazas}"
        )

    cfg = next(s for s in p3.SEMANAS_R3 if s.doc_id == doc_id)
    texto_acta, fuente_acta = p3.leer_texto_acta(cfg)
    trazas = "\n".join(f"- {r['dato']}: {r['valor']} ({r['herramienta']})" for r in meta_json["trazabilidad"])
    return (
        f"Proyecto {cfg.proyecto} · Semana {cfg.semana} · Acta fuente: {fuente_acta}\n"
        f"Semáforo calculado: {doc_info['semaforos']}\n"
        f"Sprint {cfg.sprint}: {cfg.completados} de {cfg.comprometidos} puntos\n"
        f"Hitos: {cfg.hitos}\n"
        f"Riesgos base: {cfg.riesgos_base}\n"
        f"Decisiones dirección: {cfg.decisiones_direccion}\n"
        f"Avisos trazabilidad acta: {doc_info['avisos_trazabilidad_acta']}\n"
        f"Datos trazables verificados:\n{trazas}\n\n"
        f"Texto original del acta:\n{texto_acta}"
    )


def rubrica_de(equipo: str) -> str:
    return {"e1_devassist": p1.RUBRICA_JUEZ, "e2_infrapilot": p2.RUBRICA_JUEZ, "e3_pmo_copilot": p3.RUBRICA_JUEZ}[equipo]


def ejecutar_comparativa(modelo_juez: str = MODELO_POR_DEFECTO) -> dict[str, Any]:
    resultados_equipos: dict[str, Any] = {}
    inicio_global = time.perf_counter()

    for equipo in ("e1_devassist", "e2_infrapilot", "e3_pmo_copilot"):
        base_eq = BASE_PRACTICA / equipo
        val_original = json.loads((base_eq / "salidas" / "validacion.json").read_text(encoding="utf-8"))
        rubrica = rubrica_de(equipo)
        filas: list[dict[str, Any]] = []
        print(f"\n=== Re-evaluando {equipo} con juez {modelo_juez} (solo lectura) ===", flush=True)

        for doc_info in val_original["documentos"]:
            doc_id = doc_info["doc_id"]
            texto_md = (base_eq / doc_info["ruta"]).read_text(encoding="utf-8")
            meta_json = json.loads((base_eq / "salidas" / f"{doc_id}.meta.json").read_text(encoding="utf-8"))
            datos_origen = construir_datos_origen(equipo, doc_info, meta_json)

            t0 = time.perf_counter()
            juicio_nuevo = juzgar_via_ollama(texto_md, datos_origen, rubrica, modelo=modelo_juez)
            segs = round(time.perf_counter() - t0, 1)

            nota_granite = doc_info["juicio"]["total"]
            nota_humana = NOTAS_EQUIPO[doc_id]["total"]
            fila = {
                "doc_id": doc_id,
                "nota_equipo": nota_humana,
                "detalle_equipo": NOTAS_EQUIPO[doc_id]["detalle"],
                "juez_granite": doc_info["juicio"],
                "juez_nuevo": juicio_nuevo.model_dump() | {"total": juicio_nuevo.total},
                "diff_granite_vs_equipo": nota_granite - nota_humana,
                "diff_nuevo_vs_equipo": juicio_nuevo.total - nota_humana,
                "segundos": segs,
            }
            filas.append(fila)
            print(
                f"  - {doc_id}: equipo {nota_humana}/8 | granite {nota_granite}/8 (dif {nota_granite - nota_humana:+d}) "
                f"| {modelo_juez} {juicio_nuevo.total}/8 (cumple={juicio_nuevo.cumple}, dif {juicio_nuevo.total - nota_humana:+d}) [{segs} s]",
                flush=True,
            )

        mae_granite = round(sum(abs(f["diff_granite_vs_equipo"]) for f in filas) / len(filas), 2)
        mae_nuevo = round(sum(abs(f["diff_nuevo_vs_equipo"]) for f in filas) / len(filas), 2)
        resultados_equipos[equipo] = {
            "mae_granite": mae_granite,
            "mae_nuevo": mae_nuevo,
            "documentos": filas,
        }

    total_segs = round(time.perf_counter() - inicio_global, 1)
    todas = [f for eq in resultados_equipos.values() for f in eq["documentos"]]
    salida = {
        "modelo_juez_base": "granite4:micro",
        "modelo_juez_nuevo": modelo_juez,
        "segundos_total": total_segs,
        "mae_global_granite": round(sum(abs(f["diff_granite_vs_equipo"]) for f in todas) / len(todas), 2),
        "mae_global_nuevo": round(sum(abs(f["diff_nuevo_vs_equipo"]) for f in todas) / len(todas), 2),
        "equipos": resultados_equipos,
    }
    slug = modelo_juez.replace(":", "_").replace("/", "_")
    ruta_json = BASE_PRACTICA / f"comparativa_juez_{slug}.json"
    ruta_json.write_text(json.dumps(salida, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"\nGuardado en {ruta_json.name} ({total_segs} s) · MAE global: granite={salida['mae_global_granite']} vs {modelo_juez}={salida['mae_global_nuevo']}", flush=True)
    return salida


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    modelo = sys.argv[1] if len(sys.argv) > 1 else MODELO_POR_DEFECTO
    ejecutar_comparativa(modelo)
