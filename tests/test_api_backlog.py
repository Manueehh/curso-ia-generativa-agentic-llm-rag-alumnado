"""Pruebas de la API simulada del backlog (sesión 9) contra un servidor HTTP real en un puerto libre."""
import subprocess
import sys
import threading
from pathlib import Path

import httpx
import pytest

from comun import api_backlog
from equipos.e3_pmo_copilot.herramientas import Backlog

RAIZ = Path(__file__).resolve().parent.parent


@pytest.fixture
def api(tmp_path):
    """Fábrica de clientes: ``api(fallos=1.0)`` arranca un servidor propio con un backlog temporal."""
    abiertos = []

    def arrancar(fallos=0.0, clave=api_backlog.CLAVE):
        manejador = api_backlog.crear_manejador(Backlog(tmp_path / "backlog.json"), fallos, 0.0)
        servidor = api_backlog.ServidorAPI(("127.0.0.1", 0), manejador)
        threading.Thread(target=servidor.serve_forever, daemon=True).start()
        cliente = httpx.Client(base_url=f"http://127.0.0.1:{servidor.server_port}", headers={"X-Api-Key": clave})
        abiertos.append((servidor, cliente))
        return cliente

    yield arrancar
    for servidor, cliente in abiertos:
        cliente.close()
        servidor.shutdown()
        servidor.server_close()


def test_lecturas(api):
    cliente = api()
    assert cliente.get("/salud").json() == {"estado": "ok"}
    assert {h["id"] for h in cliente.get("/historias", params={"sprint": 23}).json()} == {"FARO-142", "FARO-147", "FARO-148", "FARO-149"}


def test_404_sin_comillas_sobrantes(api):
    respuesta = api().get("/historias/FARO-999")
    assert (respuesta.status_code, respuesta.json()) == (404, {"error": "No existe FARO-999"})


def test_sprint_no_numerico_responde_400(api):
    assert api().get("/historias", params={"sprint": "abc"}).status_code == 400


@pytest.mark.parametrize("cuerpo", [b'["x"]', b"{estado", b"\xff\xfe"])
def test_patch_con_cuerpo_no_valido_responde_400(api, cuerpo):
    assert api().patch("/historias/FARO-142", content=cuerpo).status_code == 400


@pytest.mark.parametrize("opciones, codigo", [({"clave": "mala"}, 401), ({"fallos": 1.0}, 503)])
def test_patch_rechazado_nunca_pierde_la_respuesta(api, opciones, codigo):
    """Si el servidor responde sin leer el cuerpo, Windows corta la conexión de vez en cuando."""
    cliente = api(**opciones)
    assert {cliente.patch("/historias/FARO-142", json={"estado": "Hecho"}).status_code for _ in range(200)} == {codigo}


def test_se_puede_ejecutar_como_fichero(tmp_path):
    """Con el botón ▶ de VS Code o desde otra carpeta, no solo con ``python -m``."""
    resultado = subprocess.run([sys.executable, str(RAIZ / "comun" / "api_backlog.py"), "--help"], cwd=tmp_path, capture_output=True)
    assert resultado.returncode == 0, resultado.stderr.decode(errors="replace")


def test_no_arranca_dos_veces_en_el_mismo_puerto(api):
    puerto = api().base_url.port
    with pytest.raises(OSError):
        api_backlog.ServidorAPI(("127.0.0.1", puerto), api_backlog.crear_manejador(None, 0.0, 0.0))
