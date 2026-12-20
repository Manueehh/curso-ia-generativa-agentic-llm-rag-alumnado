"""Ejecutor de la práctica 9 para los tres equipos de Atlántica.

Ejemplos desde la raíz del repositorio:
    python soluciones_profesor/sesion_09/practica/practica.py todos
    python soluciones_profesor/sesion_09/practica/practica.py e3_pmo_copilot --fallos 0.3
    python soluciones_profesor/sesion_09/practica/practica.py e1_devassist --pregunta "¿Cuánto cuesta un envío urgente en rígido de 120 km y 1500 kg para Nortia?"
"""

from __future__ import annotations

import argparse
import json
import sys
import tempfile
import threading
from pathlib import Path
from typing import Any

BASE = Path(__file__).resolve().parent
RAIZ = BASE.parents[2]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from importlib import import_module  # noqa: E402
from comun.api_backlog import ServidorAPI, crear_manejador  # noqa: E402
from equipos.e3_pmo_copilot.herramientas import Backlog  # noqa: E402

PAQUETE = ".".join(p.name for p in (BASE.parent.parent, BASE.parent, BASE))
dev = import_module(f"{PAQUETE}.e1_devassist.agente")
infra = import_module(f"{PAQUETE}.e2_infrapilot.agente")
pmo = import_module(f"{PAQUETE}.e3_pmo_copilot.agente")
ClienteBacklog = import_module(f"{PAQUETE}.nucleo").ClienteBacklog

EQUIPOS = ("e1_devassist", "e2_infrapilot", "e3_pmo_copilot")

CASOS_PRACTICA_9: dict[str, list[str]] = {
    "e1_devassist": ["E1-03", "E1-04", "E1-08", "E1-09", "E1-11"],
    "e2_infrapilot": ["E2-01", "E2-02", "E2-03", "E2-06", "E2-08"],
    "e3_pmo_copilot": ["E3-01", "E3-02", "E3-06", "E3-07", "E3-09"],
}


def cargar_casos_dorados(equipo: str, ids: list[str] | None = None) -> list[dict[str, Any]]:
    prefijo = equipo[:2]
    ruta = next((RAIZ / "datos" / "atlantica" / "evaluacion").glob(f"golden_{prefijo}_*.jsonl"))
    todos = [json.loads(linea) for linea in ruta.read_text(encoding="utf-8").splitlines() if linea.strip()]
    if ids is None:
        return todos
    por_id = {c["id"]: c for c in todos}
    return [por_id[i] for i in ids]


def _arrancar_api_temporal(ruta_backlog: Path, fallos: float) -> tuple[ServidorAPI, threading.Thread, str]:
    backlog = Backlog(ruta=ruta_backlog, reiniciar=True)
    servidor = ServidorAPI(("127.0.0.1", 0), crear_manejador(backlog, fallos=fallos, latencia=0.0))
    puerto = servidor.server_address[1]
    hilo = threading.Thread(target=servidor.serve_forever, daemon=True)
    hilo.start()
    return servidor, hilo, f"http://127.0.0.1:{puerto}"


def ejecutar_equipo(
    equipo: str,
    *,
    pregunta: str | None = None,
    fallos_api: float = 0.3,
    api_url: str | None = None,
    aprobar_pruebas_aisladas: bool = True,
) -> list[dict[str, Any]]:
    carpeta_trazas = BASE / equipo / "trazas"
    if pregunta:
        casos = [{"id": "consulta", "entrada": pregunta, "esperado": ""}]
        carpeta_trazas = RAIZ / "salidas" / "practica9" / equipo
    else:
        casos = cargar_casos_dorados(equipo, CASOS_PRACTICA_9[equipo])

    servidor = None
    temp_dir = None
    servicio: Any = None
    confirmar = lambda nombre, args: False  # noqa: E731

    try:
        if equipo == "e1_devassist":
            servicio = dev.ServicioCodigo()
            modulo = dev
            confirmar = lambda nombre, args: aprobar_pruebas_aisladas and nombre == "ejecutar_pruebas"  # noqa: E731
        elif equipo == "e2_infrapilot":
            temp_dir = tempfile.TemporaryDirectory()
            servicio = infra.ServicioInfra(ruta_cambios=Path(temp_dir.name) / "solicitudes_cambio.jsonl")
            modulo = infra
        else:
            temp_dir = tempfile.TemporaryDirectory()
            ruta_backlog = Path(temp_dir.name) / "backlog.json"
            if api_url:
                url = api_url
            else:
                servidor, _, url = _arrancar_api_temporal(ruta_backlog, fallos=fallos_api)
            cliente = ClienteBacklog(url=url, tiempo_maximo=5.0, reintentos=3)
            servicio = pmo.ServicioPMO(cliente=cliente, backlog_local=Backlog(ruta=ruta_backlog, reiniciar=not api_url))
            modulo = pmo

        resumen: list[dict[str, Any]] = []
        for caso in casos:
            res = modulo.responder(
                caso["entrada"],
                servicio=servicio,
                confirmar=confirmar,
                nombre_traza=caso["id"],
                carpeta_trazas=carpeta_trazas,
                reiniciar_traza=True,
            )
            ficha: dict[str, Any] = {
                "id": caso["id"],
                "entrada": caso["entrada"],
                "esperado": caso.get("esperado", ""),
                "motivo": res.motivo,
                "terminado": res.terminado,
                "degradado": res.degradado,
                "bloqueado_entrada": res.bloqueado_entrada,
                "llamadas_modelo": res.llamadas_modelo,
                "herramientas_usadas": [p["herramienta"] for p in res.pasos],
                "segundos": round(res.segundos, 3),
                "respuesta": res.respuesta,
                "traza": str(res.traza_fichero.relative_to(RAIZ)).replace("\\", "/") if res.traza_fichero else None,
            }
            if equipo == "e3_pmo_copilot":
                ficha["peticiones_http_acumuladas"] = servicio.cliente.intentos_realizados
            resumen.append(ficha)
            print(
                f"[{equipo}] {caso['id']} | motivo={res.motivo} | pasos={len(res.pasos)} "
                f"| herramientas={ficha['herramientas_usadas']} | {ficha['segundos']}s"
            )
            if pregunta:
                print(res.respuesta)

        if not pregunta:
            destino_json = BASE / equipo / "docs" / "resultados_casos.json"
            destino_json.parent.mkdir(parents=True, exist_ok=True)
            destino_json.write_text(json.dumps(resumen, ensure_ascii=False, indent=2), encoding="utf-8")
        return resumen
    finally:
        if servidor is not None:
            servidor.shutdown()
            servidor.server_close()
        if temp_dir is not None:
            temp_dir.cleanup()


def main() -> None:
    parser = argparse.ArgumentParser(description="Ejecuta la práctica 9 para los tres equipos.")
    parser.add_argument("equipo", choices=(*EQUIPOS, "todos"))
    parser.add_argument("--pregunta", help="Consulta puntual fuera del conjunto dorado.")
    parser.add_argument("--fallos", type=float, default=0.3, help="Proporción de fallos 503 en la API del backlog (PMO).")
    parser.add_argument("--api-url", help="URL de una API del backlog ya arrancada.")
    parser.add_argument("--rechazar-pruebas", action="store_true", help="Rechaza ejecutar_pruebas en DevAssist.")
    args = parser.parse_args()

    equipos = EQUIPOS if args.equipo == "todos" else (args.equipo,)
    for equipo in equipos:
        ejecutar_equipo(
            equipo,
            pregunta=args.pregunta,
            fallos_api=args.fallos,
            api_url=args.api_url,
            aprobar_pruebas_aisladas=not args.rechazar_pruebas,
        )


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
