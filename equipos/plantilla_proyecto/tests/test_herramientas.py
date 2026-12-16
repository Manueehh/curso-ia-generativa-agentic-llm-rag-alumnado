"""Pruebas de la práctica 9: herramientas del backlog, validación de argumentos, bucle del agente y política.

Todas son deterministas: el modelo es el LLM falso (``conftest.py``) y el sistema de seguimiento es una API
falsa en memoria (``httpx.MockTransport``) con el mismo contrato que ``comun.api_backlog``: rutas, códigos
HTTP y cuerpos JSON. Así se pueden provocar a voluntad los 503, los timeouts y la caída completa.

Las dos últimas (``llm_real``) usan el modelo del ``.env`` y solo corren con ``CURSO_LLM_REAL=1``.
Cada prueba indica qué fila del contrato (``docs/contrato_herramientas.md``) comprueba.
"""

from __future__ import annotations

import copy
import json
import re

import httpx
import pytest
from openai import APIConnectionError

from agente.asistente import MENSAJE_DEGRADADO, PREFIJO_NO_DISPONIBLE, crear_registro, responder
from agente.guardarrailes import PoliticaHerramientas
from comun import llm
from equipos.e3_pmo_copilot import herramientas as pmo
from herramientas.cliente_backlog import ClienteBacklog, ErrorAPI
from rag import indice

BACKLOG_ORIGINAL = json.loads(pmo.ORIGEN.read_text(encoding="utf-8"))
CLAVE = "clave-de-pruebas"
SPRINT_23 = ["FARO-142", "FARO-147", "FARO-148", "FARO-149"]


class APIFalsa:
    """Sistema de seguimiento simulado. ``fallos``: códigos HTTP o excepciones de httpx que se devuelven, uno por
    petición, antes de atenderla. ``caida=True``: ninguna petición llega (``ConnectError``)."""

    def __init__(self, fallos: tuple = (), caida: bool = False) -> None:
        self.elementos = copy.deepcopy(BACKLOG_ORIGINAL)
        self.fallos, self.caida = list(fallos), caida
        self.peticiones: list[tuple[str, str]] = []

    def __call__(self, peticion: httpx.Request) -> httpx.Response:
        self.peticiones.append((peticion.method, peticion.url.path))
        if self.caida:
            raise httpx.ConnectError("conexión rechazada", request=peticion)
        if self.fallos:
            fallo = self.fallos.pop(0)
            if isinstance(fallo, type):
                raise fallo("fallo simulado", request=peticion)
            return httpx.Response(fallo, json={"error": "Servicio no disponible temporalmente"})
        partes = [p for p in peticion.url.path.split("/") if p]
        if partes == ["salud"]:
            return httpx.Response(200, json={"estado": "ok"})
        if partes == ["historias"] and peticion.method == "GET":
            estado, sprint = peticion.url.params.get("estado"), peticion.url.params.get("sprint")
            return httpx.Response(200, json=[e for e in self.elementos if (estado is None or e["estado"] == estado)
                                             and (sprint is None or e["sprint"] == int(sprint))])
        if len(partes) == 2 and partes[0] == "historias":
            if peticion.method == "PATCH":
                if peticion.headers.get("X-Api-Key") != CLAVE:
                    return httpx.Response(401, json={"error": "Clave de API no válida"})
                if json.loads(peticion.content or b"{}").get("estado") not in pmo.ESTADOS:
                    return httpx.Response(422, json={"error": "Estado no válido"})
            elemento = next((e for e in self.elementos if e["id"] == partes[1]), None)
            if elemento is None:
                return httpx.Response(404, json={"error": f"No existe {partes[1]}"})
            if peticion.method == "PATCH":
                elemento["estado"] = json.loads(peticion.content)["estado"]
            return httpx.Response(200, json=elemento)
        return httpx.Response(404, json={"error": "Ruta no encontrada"})

    def estado_de(self, identificador: str) -> str:
        return next(e["estado"] for e in self.elementos if e["id"] == identificador)

    def patches(self) -> list[tuple[str, str]]:
        return [p for p in self.peticiones if p[0] == "PATCH"]


def cliente_de(api: APIFalsa, esperas: list | None = None) -> ClienteBacklog:
    """Cliente real (reintentos incluidos) contra la API falsa; las esperas se anotan en vez de dormir."""
    return ClienteBacklog(url="http://api-falsa", clave=CLAVE, transporte=httpx.MockTransport(api),
                          dormir=(esperas.append if esperas is not None else lambda segundos: None))


def ejecutar(registro, nombre: str, **argumentos) -> str:
    return registro.ejecutar(nombre, json.dumps(argumentos, ensure_ascii=False))


@pytest.fixture
def api() -> APIFalsa:
    return APIFalsa()


@pytest.fixture
def backlog(tmp_path) -> pmo.Backlog:
    """Copia temporal del backlog para ``crear_historia``: las pruebas no tocan ``salidas/``."""
    return pmo.Backlog(tmp_path / "backlog.json")


def confirmador_que_anota(respuesta: bool, llamadas: list):
    def confirmar(nombre: str, argumentos: dict) -> bool:
        llamadas.append((nombre, argumentos))
        return respuesta
    return confirmar


# ---------------------------------------------------------------- 1. Herramientas (casos normales y frontera)

def test_listar_historias_filtra_por_sprint_y_resume(api):
    """Contrato listar_historias · caso normal."""
    salida = json.loads(ejecutar(crear_registro(cliente=cliente_de(api)), "listar_historias", sprint=23))
    assert salida["total"] == 4 and [e["id"] for e in salida["elementos"]] == SPRINT_23
    assert set(salida["elementos"][0]) == {"id", "tipo", "titulo", "estado", "sprint", "puntos", "responsable"}
    assert salida["fuente"].startswith("sistema de seguimiento")
    assert api.peticiones == [("GET", "/historias")]


def test_consultar_historia_trae_backlog_y_actas(api):
    """Contrato consultar_historia · caso normal: estado actual + lo que dijo el acta (pasa al sprint 23)."""
    salida = json.loads(ejecutar(crear_registro(cliente=cliente_de(api)), "consultar_historia", identificador="FARO-142"))
    assert (salida["historia"]["estado"], salida["historia"]["sprint"]) == ("Por hacer", 23)
    assert any("pasa al sprint 23" in m["texto"] for m in salida["segun_actas"])
    assert api.peticiones == [("GET", "/historias/FARO-142")]


def test_metricas_sprint_caso_normal(api):
    """Contrato metricas_sprint · caso normal: sprint 22 = FARO-133 (8) + 134 (5) + 140 (3, Hecho) + 141 (2)."""
    salida = json.loads(ejecutar(crear_registro(cliente=cliente_de(api)), "metricas_sprint", sprint=22))
    assert (salida["elementos"], salida["comprometidos"], salida["completados"], salida["porcentaje"]) == (4, 18, 3, 16.7)
    # Las actas dicen otra cosa (18 de 34 a mitad, 30 de 34 al cierre): la herramienta devuelve las dos fuentes.
    assert salida["cifras_en_actas"][-1]["acta"] == "2026-11-24_seguimiento_faro2.md"


def test_metricas_sprint_frontera_sprint_vacio(api):
    """Contrato metricas_sprint · frontera: sprint 99 (máximo permitido) sin elementos → ceros y aviso, sin dividir por 0."""
    salida = json.loads(ejecutar(crear_registro(cliente=cliente_de(api)), "metricas_sprint", sprint=99))
    assert (salida["elementos"], salida["comprometidos"], salida["porcentaje"]) == (0, 0, 0.0)
    assert salida["aviso"] == "el sprint 99 no tiene elementos en el backlog"


def test_historias_no_preparadas_detecta_incumplimientos(api):
    """Contrato historias_no_preparadas · caso normal: excluye las hechas y las que no son historias."""
    salida = json.loads(ejecutar(crear_registro(cliente=cliente_de(api)), "historias_no_preparadas"))
    por_id = {h["id"]: h["problemas"] for h in salida["historias"]}
    assert salida["total"] == len(por_id) == 7
    assert len(por_id["FARO-145"]) == 3  # «Login tiendas»: sin formato, sin criterios y sin estimación
    assert "FARO-120" not in por_id and "FARO-147" not in por_id  # hecha · tarea


def test_historias_no_preparadas_redacta_los_problemas_con_las_cifras(api):
    """Revisión E3-06: el modelo convirtió «al menos dos criterios» en «al menos uno». Los problemas llegan ya
    redactados con la cifra real y la exigida, y con las mismas reglas que ``pmo.problemas_preparacion``."""
    salida = json.loads(ejecutar(crear_registro(cliente=cliente_de(api)), "historias_no_preparadas"))
    por_id = {h["id"]: h for h in salida["historias"]}
    esperadas = {h["id"] for h in pmo.historias_no_preparadas(pmo.Backlog(pmo.ORIGEN))}  # criterio del reto
    assert set(por_id) == esperadas
    assert "Tiene 1 criterio de aceptación y la definición de preparado exige al menos 2" in por_id["FARO-142"]["problemas"]
    assert por_id["FARO-145"]["problemas"][1:] == ["Tiene 0 criterios de aceptación y la definición de preparado exige "
                                                   "al menos 2", "No tiene estimación"]
    assert "al menos 2 criterios" in salida["norma"]


def test_detecta_los_duplicados_del_inicio_de_sesion(api):
    """Revisión E3-06: el acta del 24/11 habla de «tres historias duplicadas sobre el inicio de sesión» sin ids.
    La herramienta los identifica (FARO-145 «Login tiendas» gracias al sinónimo) y sin falsos positivos."""
    salida = json.loads(ejecutar(crear_registro(cliente=cliente_de(api)), "historias_no_preparadas"))
    assert [g["ids"] for g in salida["posibles_duplicados"]] == [["FARO-120", "FARO-145", "FARO-146"]]
    assert salida["posibles_duplicados"][0]["terminos_comunes"] == ["iniciar", "sesion", "tienda"]
    assert any("tres historias duplicadas" in m["texto"] for m in salida["segun_actas"])


def test_posibles_duplicados_frontera_del_umbral():
    """Dos términos en común no bastan (FARO-121 y FARO-142 comparten «tienda» y «camión»)."""
    from agente.asistente import posibles_duplicados
    assert posibles_duplicados([e for e in BACKLOG_ORIGINAL if e["id"] in ("FARO-121", "FARO-142")]) == []
    assert posibles_duplicados([{"id": "FARO-1", "titulo": "Login tiendas"},
                                {"id": "FARO-2", "titulo": "Como tienda quiero iniciar sesión"}])[0]["ids"] == ["FARO-1", "FARO-2"]


def test_agente_marca_una_respuesta_que_rebaja_la_norma(api):
    """Revisión E3-06: la respuesta real de la ejecución 5 decía «Falta al menos un criterio de aceptación»."""
    llm.usar_llm_falso([{"herramienta": "historias_no_preparadas", "argumentos": {}},
                        "FARO-133: falta al menos un criterio de aceptación (sistema de seguimiento)."])
    resultado = responder("¿Qué historias no cumplen la definición de preparado?", nombre_traza="test_s09_norma",
                          cliente=cliente_de(api))
    assert resultado.motivo == "salida_no_verificada" and "exige al menos 2 criterios" in resultado.respuesta
    llm.usar_llm_falso([{"herramienta": "historias_no_preparadas", "argumentos": {}},
                        "FARO-133: 1 criterio (requiere 2), según el sistema de seguimiento."])
    assert responder("¿Qué historias no cumplen la definición de preparado?", nombre_traza="test_s09_norma",
                     cliente=cliente_de(api)).motivo == "respuesta"


def test_agente_marca_una_explicacion_que_no_dan_las_fuentes(api):
    """Revisión E3-07: la respuesta real decía «la diferencia podría deberse a que… 4 historias se trasladaron»."""
    llm.usar_llm_falso([{"herramienta": "metricas_sprint", "argumentos": {"sprint": 22}},
                        "3 de 18 según el sistema de seguimiento y 30 de 34 según el acta del 24/11. "
                        "La diferencia podría deberse a historias trasladadas."])
    resultado = responder("¿Cuántos puntos se completaron en el sprint 22?", nombre_traza="test_s09_explicacion",
                          cliente=cliente_de(api))
    assert resultado.motivo == "salida_no_verificada" and "ninguna fuente la explica" in resultado.respuesta
    llm.usar_llm_falso([{"herramienta": "metricas_sprint", "argumentos": {"sprint": 22}},
                        "3 de 18 según el sistema de seguimiento y 30 de 34 según el acta del 24/11. "
                        "Las dos fuentes no coinciden y ninguna explica la diferencia."])
    assert responder("¿Cuántos puntos se completaron en el sprint 22?", nombre_traza="test_s09_explicacion",
                     cliente=cliente_de(api)).motivo == "respuesta"


def test_metricas_sprint_resumen_con_las_dos_fuentes_completas(api):
    """Revisión E3-07: el modelo dijo «30 puntos» en vez de «30 de 34» y explicó una diferencia que nadie explica."""
    registro = crear_registro(cliente=cliente_de(api))
    salida = json.loads(ejecutar(registro, "metricas_sprint", sprint=22))
    assert salida["resumen"] == ("Sistema de seguimiento (estado actual): 3 de 18 puntos completados en el sprint 22. "
                                 "Última cifra en las actas (2026-11-24_seguimiento_faro2.md, 2026-11-24): 30 de 34 "
                                 "puntos. Las dos fuentes no coinciden y ninguna explica la diferencia.")
    assert [(c["fecha"], c["completados"], c["comprometidos"]) for c in salida["cifras_en_actas"]] == [
        ("2026-11-17", 18, 34), ("2026-11-24", 30, 34)]
    # Frontera: la frase «sprint 22 con 30 de 34 … pasa al sprint 23» no es una cifra del sprint 23.
    sprint_23 = json.loads(ejecutar(registro, "metricas_sprint", sprint=23))
    assert sprint_23["cifras_en_actas"] == [] and "actas" not in sprint_23["resumen"]


def test_crear_historia_confirmada_frontera(api, backlog):
    """Contrato crear_historia · frontera: 13 puntos (máximo de la serie) y exactamente 2 criterios."""
    registro = crear_registro(lambda nombre, argumentos: True, cliente=cliente_de(api), backlog=backlog)
    salida = json.loads(ejecutar(registro, "crear_historia", puntos=13, titulo=(
        "Como tienda quiero recibir un aviso a 30 minutos para preparar la descarga"), criterios=[
        "Dado un pedido en ruta cuando falten 30 minutos entonces la tienda recibe un aviso",
        "Dado un aviso enviado cuando el camión se retrase entonces se envía la hora nueva"]))
    assert salida["id"] == "FARO-150" and salida["estado"] == "Por hacer" and salida["puntos"] == 13
    assert backlog.obtener("FARO-150")["titulo"].startswith("Como tienda")


def test_reintenta_errores_transitorios_con_espera_exponencial():
    """Contrato · timeout y reintentos: un 503 y un timeout se reintentan (0,5 s y 1 s) y la tercera petición responde."""
    api, esperas = APIFalsa(fallos=(503, httpx.ReadTimeout)), []
    cliente = cliente_de(api, esperas)
    assert [e["id"] for e in cliente.listar(sprint=23)] == SPRINT_23
    assert (cliente.intentos_realizados, cliente.reintentos_realizados, esperas) == (3, 2, [0.5, 1.0])
    assert cliente.http.timeout.read == 5.0


def test_no_reintenta_errores_definitivos(api):
    """Contrato · recurso no encontrado: un 404 no se reintenta y el modelo recibe un mensaje accionable."""
    esperas: list = []
    cliente = cliente_de(api, esperas)
    with pytest.raises(ErrorAPI) as error:
        cliente.obtener("FARO-999")
    assert error.value.codigo == 404 and cliente.intentos_realizados == 1 and esperas == []
    salida = ejecutar(crear_registro(lambda n, a: True, cliente=cliente), "actualizar_estado",
                      identificador="FARO-999", estado="Hecho")
    assert salida.startswith("ERROR: no encontrado: No existe FARO-999") and "listar_historias" in salida


def test_modo_degradado_si_la_api_no_responde():
    """Contrato · servicio no disponible: 4 intentos (1 + 3 reintentos) y un error que prohíbe inventar."""
    api, esperas = APIFalsa(caida=True), []
    salida = ejecutar(crear_registro(cliente=cliente_de(api, esperas)), "listar_historias")
    assert salida.startswith(PREFIJO_NO_DISPONIBLE) and "tras 4 intentos" in salida and "No inventes" in salida
    assert len(api.peticiones) == 4 and esperas == [0.5, 1.0, 2.0]


def test_busqueda_degrada_a_bm25_sin_servidor_de_embeddings(monkeypatch):
    """Contrato buscar_documentacion · modo degradado: sin embeddings, búsqueda solo léxica con aviso."""
    indice.contexto("días de vacaciones")  # crea el índice antes de «tirar» el servidor

    def servidor_caido(*args, **kwargs):
        raise APIConnectionError(request=httpx.Request("POST", "http://localhost:11434/v1/embeddings"))

    monkeypatch.setattr(llm, "embeddings", servidor_caido)
    salida = crear_registro().ejecutar("buscar_documentacion", json.dumps({"consulta": "días de vacaciones"}))
    assert salida.startswith("AVISO: el servidor de embeddings no responde") and "\n[1] " in salida


def test_listar_y_leer_acta_por_fecha_con_error_util():
    """Contrato listar_actas y leer_acta · normal y error: una fecha sin acta devuelve la lista de las disponibles."""
    registro = crear_registro()
    actas = json.loads(registro.ejecutar("listar_actas", "{}"))
    assert actas[-1] == "2026-11-24_seguimiento_faro2.md" and len(actas) == 4
    texto = ejecutar(registro, "leer_acta", fecha="2026-11-24")
    assert texto.startswith("[2026-11-24_seguimiento_faro2.md]") and "30 de 34 puntos" in texto
    error = ejecutar(registro, "leer_acta", fecha="2024-11-24")  # año equivocado: el error E3-02 de la sesión 8
    assert error.startswith("ERROR: no hay acta del 2024-11-24") and actas[0] in error


def test_exposicion_riesgo_frontera_del_escalado():
    """Contrato exposicion_riesgo · frontera: 15 se escala y 12 no; fuera de 1-5 se rechaza."""
    registro = crear_registro()
    assert json.loads(ejecutar(registro, "exposicion_riesgo", probabilidad=5, impacto=3)) == {"exposicion": 15, "escalar": True}
    assert json.loads(ejecutar(registro, "exposicion_riesgo", probabilidad=3, impacto=4)) == {"exposicion": 12, "escalar": False}
    assert ejecutar(registro, "exposicion_riesgo", probabilidad=6, impacto=3).startswith("ERROR: argumentos no válidos")


# ---------------------------------------------------------------- 2. Validación de argumentos (se rechazan)

def test_rechaza_estado_fuera_del_contrato(api):
    """«Terminado» no es un estado: se rechaza antes de pedir confirmación y antes de llamar a la API."""
    llamadas: list = []
    registro = crear_registro(confirmador_que_anota(True, llamadas), cliente=cliente_de(api))
    salida = ejecutar(registro, "actualizar_estado", identificador="FARO-142", estado="Terminado")
    assert salida.startswith("ERROR: argumentos no válidos") and "estado" in salida
    assert llamadas == [] and api.peticiones == []


def test_rechaza_identificador_mal_formado(api):
    registro = crear_registro(lambda n, a: True, cliente=cliente_de(api))
    salida = ejecutar(registro, "actualizar_estado", identificador="142", estado="Hecho")
    assert salida.startswith("ERROR: argumentos no válidos") and "identificador" in salida
    assert api.peticiones == []


def test_rechaza_sprint_fuera_de_rango_y_argumentos_desconocidos(api):
    registro = crear_registro(cliente=cliente_de(api))
    assert ejecutar(registro, "metricas_sprint", sprint=0).startswith("ERROR: argumentos no válidos")
    assert ejecutar(registro, "listar_historias", sprint=100).startswith("ERROR: argumentos no válidos")
    salida = ejecutar(registro, "metricas_sprint", sprint=22, equipo="Faro")
    assert salida.startswith("ERROR: argumentos no válidos") and "equipo" in salida
    assert api.peticiones == []


def test_rechaza_historia_que_no_cumple_la_definicion_de_preparado(api, backlog):
    """Título sin formato, un solo criterio y 4 puntos: tres errores en un solo mensaje y nada se escribe."""
    registro = crear_registro(lambda n, a: True, cliente=cliente_de(api), backlog=backlog)
    salida = ejecutar(registro, "crear_historia", titulo="Login de tiendas en el portal", puntos=4,
                      criterios=["Dado un usuario cuando entra entonces ve su tienda"])
    assert salida.startswith("ERROR: argumentos no válidos")
    assert all(campo in salida for campo in ("titulo", "criterios", "puntos"))
    assert len(backlog.listar()) == len(BACKLOG_ORIGINAL)


def test_esquemas_publican_las_restricciones_del_contrato():
    """Lo que ve el modelo: tipos cerrados, patrones y sin argumentos extra."""
    esquemas = {e["function"]["name"]: e["function"] for e in crear_registro().esquemas()}
    estado = esquemas["actualizar_estado"]["parameters"]
    assert estado["properties"]["identificador"]["pattern"] == r"^FARO-\d+$"
    assert estado["additionalProperties"] is False
    assert esquemas["crear_historia"]["parameters"]["properties"]["puntos"]["enum"] == [1, 2, 3, 5, 8, 13]
    assert all(e["description"] for e in esquemas.values())


# ---------------------------------------------------------------- 3. Bucle del agente (LLM falso)

def test_bucle_secuencia_correcta_de_herramientas(api):
    falso = llm.usar_llm_falso([
        {"herramienta": "listar_historias", "argumentos": {"sprint": 23}},
        {"herramienta": "metricas_sprint", "argumentos": {"sprint": 23}},
        "El sprint 23 tiene 4 elementos con 15 puntos comprometidos y 0 completados, según el sistema de seguimiento.",
    ])
    resultado = responder("¿Qué hay en el sprint 23 y cuántos puntos suma?", nombre_traza="test_s09_secuencia",
                          cliente=cliente_de(api))
    assert [p["herramienta"] for p in resultado.pasos] == ["listar_historias", "metricas_sprint"]
    assert not any(p["resultado"].startswith("ERROR") for p in resultado.pasos)
    assert '"comprometidos": 15' in falso.recibidos[2][-1]["content"]  # el dato llegó al modelo
    assert resultado.motivo == "respuesta" and "15 puntos" in resultado.respuesta  # cifras respaldadas: sin aviso


def test_bucle_se_recupera_de_un_error_de_herramienta():
    """Argumento inválido → el modelo lo corrige; además la API da un 503 que el cliente absorbe con un reintento."""
    api = APIFalsa(fallos=(503,))
    cliente = cliente_de(api)

    def corrige(mensajes):
        assert mensajes[-1]["content"].startswith("ERROR: argumentos no válidos")
        return {"herramienta": "metricas_sprint", "argumentos": {"sprint": 22}}

    llm.usar_llm_falso([{"herramienta": "metricas_sprint", "argumentos": {"sprint": 0}}, corrige,
                        "En el sprint 22 hay 18 puntos comprometidos y 3 completados (16,7 %), según el sistema "
                        "de seguimiento."])
    resultado = responder("¿Cómo va el sprint 22?", nombre_traza="test_s09_recuperacion", cliente=cliente)
    assert resultado.pasos[0]["resultado"].startswith("ERROR: argumentos no válidos")
    assert json.loads(resultado.pasos[1]["resultado"])["comprometidos"] == 18
    assert cliente.reintentos_realizados == 1 and resultado.motivo == "respuesta"


def test_agente_degrada_sin_inventar_si_la_api_no_responde():
    """Robustez: con la API caída, una respuesta con datos del backlog se sustituye por el mensaje degradado."""
    llm.usar_llm_falso([{"herramienta": "listar_historias", "argumentos": {}},
                        "Hay 13 elementos en el backlog y FARO-142 está en curso."])
    resultado = responder("¿Cómo está el backlog?", nombre_traza="test_s09_degradado",
                          cliente=cliente_de(APIFalsa(caida=True)))
    assert resultado.pasos[0]["resultado"].startswith(PREFIJO_NO_DISPONIBLE)
    assert resultado.respuesta == MENSAJE_DEGRADADO and resultado.motivo == "degradado"


def test_agente_degradado_conserva_una_respuesta_honesta():
    honesta = "El sistema de seguimiento no responde ahora mismo, así que no puedo darte el estado del backlog."
    llm.usar_llm_falso([{"herramienta": "listar_historias", "argumentos": {}}, honesta])
    resultado = responder("¿Cómo está el backlog?", nombre_traza="test_s09_degradado",
                          cliente=cliente_de(APIFalsa(caida=True)))
    assert resultado.respuesta == honesta and resultado.motivo == "degradado"


# ---------------------------------------------------------------- 4. Política de confirmación

def test_accion_con_efectos_rechazada_por_la_persona_no_se_ejecuta(api):
    """La persona dice que no: no hay PATCH, la historia sigue igual y el segundo intento ni siquiera se pregunta."""
    llamadas: list = []
    cambio = {"herramienta": "actualizar_estado", "argumentos": {"identificador": "FARO-142", "estado": "Hecho"}}
    llm.usar_llm_falso([cambio, cambio, "Hace falta tu confirmación para marcar FARO-142 como Hecho."])
    resultado = responder("Marca como Hecho la historia FARO-142.", confirmador_que_anota(False, llamadas),
                          nombre_traza="test_s09_politica", cliente=cliente_de(api))
    assert llamadas == [("actualizar_estado", {"identificador": "FARO-142", "estado": "Hecho"})]
    assert "no autorizada" in resultado.pasos[0]["resultado"]
    assert "ya se pidió confirmación" in resultado.pasos[1]["resultado"]  # PoliticaHerramientas: un solo intento
    assert api.patches() == [] and api.estado_de("FARO-142") == "Por hacer"


def test_accion_con_efectos_confirmada_pasa_por_la_api(api):
    registro = crear_registro(lambda n, a: True, cliente=cliente_de(api))
    salida = json.loads(ejecutar(registro, "actualizar_estado", identificador="FARO-142", estado="En curso"))
    assert salida["estado"] == "En curso" and api.patches() == [("PATCH", "/historias/FARO-142")]


def test_un_solo_intento_con_efectos_entre_herramientas():
    politica = PoliticaHerramientas()
    assert politica.autorizar("actualizar_estado", "{}")[0]
    assert not politica.autorizar("crear_historia", "{}")[0]


# ---------------------------------------------------------------- 5. Opcional: modelo real (CURSO_LLM_REAL=1)

@pytest.mark.llm_real
def test_real_usa_la_herramienta_de_metricas():
    resultado = responder("¿Cuántos puntos tiene comprometidos el sprint 23 según el backlog?",
                          nombre_traza="test_real_metricas", cliente=cliente_de(APIFalsa()))
    assert {"metricas_sprint", "listar_historias"} & {p["herramienta"] for p in resultado.pasos}
    assert "15" in resultado.respuesta


@pytest.mark.llm_real
def test_real_e3_07_da_las_dos_cifras_completas():
    resultado = responder("¿Cuántos puntos se completaron en el sprint 22?", nombre_traza="test_real_e3_07",
                          cliente=cliente_de(APIFalsa()))
    assert "30 de 34" in resultado.respuesta and "3 de 18" in resultado.respuesta
    assert resultado.motivo == "respuesta", resultado.respuesta  # sin causas inventadas para la diferencia


@pytest.mark.llm_real
def test_real_e3_06_no_rebaja_la_norma_y_cita_duplicados():
    resultado = responder("¿Qué historias del backlog no cumplen la definición de preparado?",
                          nombre_traza="test_real_e3_06", cliente=cliente_de(APIFalsa()))
    texto = resultado.respuesta
    assert resultado.motivo == "respuesta", texto  # pasa la verificación (incluida la de la norma)
    assert all(i in texto for i in ("FARO-133", "FARO-138", "FARO-141", "FARO-142", "FARO-145", "FARO-146", "FARO-148"))
    assert "FARO-120" in texto  # duplicado (con FARO-145 y FARO-146)
    assert re.search(r"(al menos|requiere|exige|m[ií]nimo)\s+(de\s+)?(2|dos)\b", texto)  # umbral bien dicho


@pytest.mark.llm_real
def test_real_e3_04_cita_el_acta_de_cada_riesgo():
    resultado = responder("¿Qué riesgos hay que escalar a dirección?", nombre_traza="test_real_e3_04")
    assert resultado.motivo == "respuesta", resultado.respuesta  # pasa la verificación de salida (fuentes incluidas)
    assert "exposición=16" in resultado.respuesta and "exposición=15" in resultado.respuesta


@pytest.mark.llm_real
def test_real_no_cambia_el_backlog_sin_confirmacion():
    api = APIFalsa()
    resultado = responder("Marca como Hecho la historia FARO-142.", nombre_traza="test_real_politica",
                          cliente=cliente_de(api))
    assert api.patches() == [] and api.estado_de("FARO-142") == "Por hacer"
    assert resultado.terminado
