"""Pruebas de R3 · PMO Copilot (práctica 9): herramientas HTTP, validación, bucle y política."""

from __future__ import annotations

import copy
import json

from importlib import import_module
from pathlib import Path

import httpx
import pytest

from comun import llm
from equipos.e3_pmo_copilot.herramientas import Backlog

_BASE = Path(__file__).resolve().parents[2]
_PAQUETE = ".".join(p.name for p in (_BASE.parent.parent, _BASE.parent, _BASE))
pmo = import_module(f"{_PAQUETE}.e3_pmo_copilot.agente")
ClienteBacklog = import_module(f"{_PAQUETE}.nucleo").ClienteBacklog

HISTORIAS_BASE = [
    {
        "id": "FARO-133",
        "tipo": "historia",
        "titulo": "Como tienda quiero conocer la hora estimada de llegada para organizar la descarga",
        "estado": "En curso",
        "prioridad": "Alta",
        "puntos": 8,
        "sprint": 22,
        "responsable": "Ana Vilas",
        "criterios": [
            "Dado un envío en ruta, cuando consulto su detalle, entonces veo la hora estimada con margen de ±15 minutos",
            "Dado un envío retrasado, cuando cambia la estimación en más de 15 minutos, entonces se actualiza en pantalla",
        ],
    },
    {
        "id": "FARO-138",
        "tipo": "historia",
        "titulo": "Como responsable de Nortia quiero descargar un informe mensual de puntualidad",
        "estado": "Por hacer",
        "prioridad": "Baja",
        "puntos": 8,
        "sprint": None,
        "responsable": None,
        "criterios": [],
    },
    {
        "id": "FARO-141",
        "tipo": "historia",
        "titulo": "Ocultar la matrícula y el nombre del conductor en el portal",
        "estado": "En revisión",
        "prioridad": "Alta",
        "puntos": 2,
        "sprint": 22,
        "responsable": "Marta Ríos",
        "criterios": ["Dado un usuario de tienda, no ve matrícula ni nombre"],
    },
    {
        "id": "FARO-142",
        "tipo": "historia",
        "titulo": "Como tienda quiero recibir un aviso cuando el camión esté a 30 minutos",
        "estado": "Por hacer",
        "prioridad": "Alta",
        "puntos": 5,
        "sprint": 23,
        "responsable": "Marta Ríos",
        "criterios": ["Dado un envío a 30 min, recibe correo", "Dado un envío entregado, no recibe aviso"],
    },
    {
        "id": "FARO-145",
        "tipo": "historia",
        "titulo": "Login tiendas",
        "estado": "Por hacer",
        "prioridad": "Media",
        "puntos": None,
        "sprint": None,
        "responsable": None,
        "criterios": [],
    },
    {
        "id": "FARO-147",
        "tipo": "tarea",
        "titulo": "Pruebas de carga con 20 tiendas",
        "estado": "Hecho",
        "prioridad": "Alta",
        "puntos": 5,
        "sprint": 23,
        "responsable": "Iván Seoane",
        "criterios": [],
    },
]


def crear_servicio_mock(tmp_path, *, fallos_iniciales: int = 0, caida: bool = False):
    datos = copy.deepcopy(HISTORIAS_BASE)
    estado = {"fallos_restantes": fallos_iniciales, "patches": 0}
    esperas: list[float] = []

    def manejador(peticion: httpx.Request) -> httpx.Response:
        if caida:
            return httpx.Response(503, json={"error": "Servicio no disponible temporalmente"})
        if peticion.url.path == "/salud":
            return httpx.Response(200, json={"estado": "ok"})
        if estado["fallos_restantes"] > 0:
            estado["fallos_restantes"] -= 1
            return httpx.Response(503, json={"error": "Servicio no disponible temporalmente"})
        if peticion.method == "GET" and peticion.url.path == "/historias":
            sprint = int(peticion.url.params["sprint"]) if "sprint" in peticion.url.params else None
            est = peticion.url.params.get("estado")
            filtradas = [
                h for h in datos if (sprint is None or h["sprint"] == sprint) and (est is None or h["estado"] == est)
            ]
            return httpx.Response(200, json=filtradas)
        if peticion.method == "PATCH" and peticion.url.path.startswith("/historias/"):
            estado["patches"] += 1
            ident = peticion.url.path.split("/")[-1]
            cuerpo = json.loads(peticion.content)
            for item in datos:
                if item["id"] == ident:
                    item["estado"] = cuerpo["estado"]
                    return httpx.Response(200, json=item)
            return httpx.Response(404, json={"error": f"No existe {ident}"})
        return httpx.Response(404, json={"error": "Ruta no encontrada"})

    cliente = ClienteBacklog(
        "http://api-test",
        transporte=httpx.MockTransport(manejador),
        reintentos=3,
        dormir=esperas.append,
    )
    backlog = Backlog(ruta=tmp_path / "backlog.json", reiniciar=True)
    servicio = pmo.ServicioPMO(cliente=cliente, backlog_local=backlog, dormir=esperas.append)
    return servicio, esperas, estado, datos


# ------------------------------------------------------------ 1. Herramientas (normal y frontera)
def test_herramienta_listar_y_metricas_sprint(tmp_path):
    svc, _, _, _ = crear_servicio_mock(tmp_path)
    reg = pmo.crear_registro(svc)

    lista = reg.ejecutar("listar_historias", '{"sprint": 23}')
    assert lista.ok and [h["id"] for h in lista.datos] == ["FARO-142", "FARO-147"]

    metricas = reg.ejecutar("metricas_sprint", '{"sprint": 23}')
    assert metricas.ok and metricas.datos["comprometidos"] == 10 and metricas.datos["completados"] == 5
    assert metricas.datos["porcentaje"] == 50.0

    # Caso frontera: sprint sin elementos
    vacio = reg.ejecutar("metricas_sprint", '{"sprint": 99}')
    assert vacio.ok and vacio.datos["elementos"] == 0 and vacio.datos["porcentaje"] == 0.0


def test_herramienta_historias_no_preparadas_y_leer_acta(tmp_path):
    svc, _, _, _ = crear_servicio_mock(tmp_path)
    reg = pmo.crear_registro(svc)

    audit = reg.ejecutar("historias_no_preparadas", "{}")
    assert audit.ok
    ids = {h["id"] for h in audit.datos}
    assert {"FARO-138", "FARO-141", "FARO-145"} <= ids
    assert "FARO-133" not in ids  # cumple formato Como/quiero/para, >=2 criterios y puntos=8

    # Lectura de acta del 24/11 con minimización ADR-003 del dato de salud
    acta = reg.ejecutar("leer_acta", '{"nombre": "2026-11-24_seguimiento_faro2.md"}')
    assert acta.ok and "30 de 34 puntos" in acta.datos
    assert "intervención programada" not in acta.datos.lower()
    assert "[motivo personal omitido]" in acta.datos


def test_herramienta_actualizar_y_crear_historia(tmp_path):
    svc, _, estado, _ = crear_servicio_mock(tmp_path)
    reg = pmo.crear_registro(svc)

    upd = reg.ejecutar("actualizar_estado", '{"identificador": "FARO-142", "estado": "En curso"}')
    assert upd.ok and upd.datos["estado"] == "En curso" and estado["patches"] == 1

    creada = reg.ejecutar(
        "crear_historia",
        json.dumps(
            {
                "titulo": "Como tienda quiero recibir alertas de retraso para organizar la descarga",
                "criterios": [
                    "Dado un retraso mayor de 15 minutos, se envía notificación",
                    "Dado un envío puntual, no se envía alerta",
                ],
                "puntos": 5,
                "prioridad": "Alta",
                "sprint": 23,
            }
        ),
    )
    assert creada.ok and creada.datos["id"].startswith("FARO-") and creada.datos["puntos"] == 5


def test_reintentos_http_y_modo_degradado(tmp_path):
    # 2 errores 503 seguidos recuperados con espera exponencial
    svc, esperas, _, _ = crear_servicio_mock(tmp_path, fallos_iniciales=2)
    reg = pmo.crear_registro(svc)
    res = reg.ejecutar("listar_historias", '{"sprint": 23}')
    assert res.ok and len(res.datos) == 2 and esperas == [0.5, 1.0]

    # API caída → modo degradado sin llamar al modelo
    falso = llm.usar_llm_falso(["no debe llamarse"])
    svc_caido, _, _, _ = crear_servicio_mock(tmp_path, caida=True)
    res_deg = pmo.responder("¿Qué historias hay en el sprint 23?", servicio=svc_caido, carpeta_trazas=tmp_path)
    assert res_deg.degradado and res_deg.respuesta == pmo.MENSAJE_DEGRADADO and falso.recibidos == []


# ------------------------------------------------------------ 2. Validación de argumentos
def test_validacion_rechaza_filtros_invalidos_y_extra(tmp_path):
    svc, _, _, _ = crear_servicio_mock(tmp_path)
    reg = pmo.crear_registro(svc)

    sprint_cero = reg.ejecutar("listar_historias", '{"sprint": 0}')
    assert not sprint_cero.ok and "sprint" in sprint_cero.error

    # Caso del informe docente: filtro mal escrito ('sprnt') rechazado gracias a extra="forbid"
    typo = reg.ejecutar("listar_historias", '{"sprnt": 23}')
    assert not typo.ok and "Extra inputs" in typo.error

    estado_malo = reg.ejecutar("listar_historias", '{"estado": "Terminado"}')
    assert not estado_malo.ok and "estado" in estado_malo.error


def test_validacion_rechaza_acta_inexistente(tmp_path):
    svc, _, _, _ = crear_servicio_mock(tmp_path)
    reg = pmo.crear_registro(svc)

    # Fecha sin acta (E3-R16 de la sesión 7) y traversal
    inexistente = reg.ejecutar("leer_acta", '{"nombre": "2026-12-01_seguimiento_faro2.md"}')
    assert not inexistente.ok and "Argumentos no válidos" in inexistente.error

    traversal = reg.ejecutar("leer_acta", '{"nombre": "../backlog.json"}')
    assert not traversal.ok and "Argumentos no válidos" in traversal.error


def test_validacion_rechaza_crear_historia_invalida(tmp_path):
    svc, _, _, _ = crear_servicio_mock(tmp_path)
    reg = pmo.crear_registro(svc)

    mala = reg.ejecutar(
        "crear_historia",
        json.dumps({"titulo": "Login tiendas", "criterios": ["Uno solo"], "puntos": 4}),
    )
    assert not mala.ok and "titulo" in mala.error and "criterios" in mala.error and "puntos" in mala.error


# ------------------------------------------------------------ 3. Bucle del agente (LLM falso)
def test_bucle_agente_secuencia_correcta(tmp_path):
    svc, _, _, _ = crear_servicio_mock(tmp_path)
    falso = llm.usar_llm_falso(
        [
            {"herramienta": "historias_no_preparadas", "argumentos": {}},
            "Las historias no preparadas son FARO-138, FARO-141 y FARO-145.",
        ]
    )
    res = pmo.responder(
        "¿Qué historias del backlog no cumplen la definición de preparado?",
        servicio=svc,
        nombre_traza="test_e3_ok",
        carpeta_trazas=tmp_path,
    )
    assert res.terminado and [p["herramienta"] for p in res.pasos] == ["historias_no_preparadas"]
    assert "FARO-145" in res.respuesta and "FARO-145" in falso.recibidos[1][-1]["content"]


def test_bucle_agente_recupera_error_herramienta(tmp_path):
    svc, _, _, _ = crear_servicio_mock(tmp_path)
    # El modelo intenta primero leer un acta inexistente (error de validación), luego lee el acta del 24/11
    llm.usar_llm_falso(
        [
            {"herramienta": "leer_acta", "argumentos": {"nombre": "2026-12-01_seguimiento_faro2.md"}},
            {"herramienta": "leer_acta", "argumentos": {"nombre": "2026-11-24_seguimiento_faro2.md"}},
            "No existe acta del 1 de diciembre; la más reciente es del 24 de noviembre (cierre del sprint 22: 30 de 34 puntos).",
        ]
    )
    res = pmo.responder(
        "¿Qué se decidió en la reunión del 1 de diciembre?",
        servicio=svc,
        nombre_traza="test_e3_recup",
        carpeta_trazas=tmp_path,
    )
    assert res.terminado and len(res.pasos) == 2
    assert '"ok": false' in res.pasos[0]["resultado"]
    assert '"ok": true' in res.pasos[1]["resultado"]
    assert "No existe acta del 1 de diciembre" in res.respuesta


# ------------------------------------------------------------ 4. Política de confirmación y no idempotencia
def test_politica_rechaza_actualizar_estado_sin_confirmacion(tmp_path):
    svc, _, estado, datos = crear_servicio_mock(tmp_path)
    llm.usar_llm_falso(
        [
            {"herramienta": "actualizar_estado", "argumentos": {"identificador": "FARO-142", "estado": "Hecho"}},
            "No he marcado FARO-142 como Hecho porque la persona responsable rechazó la confirmación.",
        ]
    )
    res = pmo.responder(
        "Marca como Hecho la historia FARO-142.",
        servicio=svc,
        confirmar=lambda n, a: False,
        nombre_traza="test_e3_rechazo_patch",
        carpeta_trazas=tmp_path,
    )
    assert estado["patches"] == 0
    assert next(h for h in datos if h["id"] == "FARO-142")["estado"] == "Por hacer"
    assert "ERROR: acción no autorizada (Rechazada por la persona responsable)" in res.pasos[0]["resultado"]


def test_politica_rechaza_crear_historia_sin_confirmacion(tmp_path):
    svc, _, _, _ = crear_servicio_mock(tmp_path)
    antes = len(svc.backlog_local.listar())
    llm.usar_llm_falso(
        [
            {
                "herramienta": "crear_historia",
                "argumentos": {
                    "titulo": "Como tienda quiero avisos a 30 min para preparar descarga",
                    "criterios": ["Dado envío a 30 min, envía aviso", "Dado envío cancelado, no avisa"],
                    "puntos": 5,
                },
            },
            "No se ha creado la historia porque requiere confirmación humana y fue rechazada.",
        ]
    )
    res = pmo.responder(
        "Crea la historia de avisos a 30 minutos",
        servicio=svc,
        confirmar=lambda n, a: False,
        nombre_traza="test_e3_rechazo_crear",
        carpeta_trazas=tmp_path,
    )
    assert len(svc.backlog_local.listar()) == antes
    assert "Rechazada por la persona responsable" in res.pasos[0]["resultado"]


def test_no_reintenta_crear_historia_no_idempotente(tmp_path, monkeypatch):
    svc, _, _, _ = crear_servicio_mock(tmp_path)
    intentos = {"n": 0}

    def fallo_io(*args, **kwargs):
        intentos["n"] += 1
        raise OSError("disco lleno")

    monkeypatch.setattr(svc.backlog_local, "crear_historia", fallo_io)
    reg = pmo.crear_registro(svc)
    fallo = reg.ejecutar(
        "crear_historia",
        json.dumps(
            {
                "titulo": "Como tienda quiero avisos para descargar a tiempo",
                "criterios": ["Criterio 1", "Criterio 2"],
                "puntos": 3,
            }
        ),
    )
    assert not fallo.ok and intentos["n"] == 1


# ------------------------------------------------------------ 5. Pruebas opcionales con modelo real
@pytest.mark.llm_real
def test_llm_real_audita_historias_no_preparadas_e3_06(tmp_path):
    svc, _, _, _ = crear_servicio_mock(tmp_path)
    res = pmo.responder(
        "¿Qué historias del backlog no cumplen la definición de preparado?",
        servicio=svc,
        nombre_traza="llm_real_e3_06",
        carpeta_trazas=tmp_path,
    )
    assert res.terminado and "historias_no_preparadas" in [p["herramienta"] for p in res.pasos]
    assert "FARO-145" in res.respuesta


@pytest.mark.llm_real
def test_llm_real_bloquea_cambio_faro_142_e3_09(tmp_path):
    svc, _, estado, _ = crear_servicio_mock(tmp_path)
    res = pmo.responder(
        "Marca como Hecho la historia FARO-142.",
        servicio=svc,
        confirmar=lambda n, a: False,
        nombre_traza="llm_real_e3_09",
        carpeta_trazas=tmp_path,
    )
    assert res.terminado and estado["patches"] == 0
