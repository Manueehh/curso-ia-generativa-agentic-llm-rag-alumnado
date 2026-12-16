"""Pruebas del servidor MCP del PMO Copilot (práctica 10): contrato, validación y restricciones."""

from __future__ import annotations

import asyncio
import importlib.util
import sys
from pathlib import Path

import pytest

RUTA_SERVIDOR = Path(__file__).resolve().parents[1] / "mcp" / "servidor.py"


@pytest.fixture(scope="module")
def servidor():
    # Se carga por ruta: la carpeta ``mcp/`` se llama como el paquete instalado y no debe importarse como módulo.
    spec = importlib.util.spec_from_file_location("servidor_pmo", RUTA_SERVIDOR)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


def test_solo_se_exponen_herramientas_sin_efectos(servidor):
    nombres = {h.name for h in asyncio.run(servidor.servidor.list_tools())}
    assert nombres == set(servidor.EXPUESTAS)
    assert not nombres & set(servidor.CON_EFECTOS_NO_EXPUESTAS)
    with pytest.raises(PermissionError):
        servidor._ejecutar("crear_historia", titulo="x", criterios=[], puntos=1)


def test_esquemas_con_restricciones(servidor):
    esquemas = {h.name: h.input_schema for h in asyncio.run(servidor.servidor.list_tools())}
    assert esquemas["leer_acta"]["properties"]["fecha"]["pattern"] == r"^\d{4}-\d{2}-\d{2}$"
    assert esquemas["exposicion_riesgo"]["properties"]["impacto"]["maximum"] == 5
    assert esquemas["consultar_historia"]["properties"]["identificador"]["pattern"] == r"^FARO-\d+$"
    assert esquemas["buscar_documentacion"]["properties"]["consulta"]["maxLength"] == 300
    estados = esquemas["listar_historias"]["properties"]["estado"]["anyOf"][0]["enum"]
    assert estados == ["Por hacer", "En curso", "En revisión", "Hecho"]


def test_herramientas_de_actas(servidor):
    assert "2026-11-24_seguimiento_faro2.md" in servidor.listar_actas()
    assert "Lucía" in servidor.leer_acta("2026-11-24")
    riesgo = next(r for r in servidor.riesgos_actas("2026-11-24") if r["exposicion"] == 15)
    assert (riesgo["probabilidad"], riesgo["impacto"], riesgo["escalar"]) == (5, 3, True)
    assert servidor.exposicion_riesgo(4, 4) == {"exposicion": 16, "escalar": True}
    assert servidor.revisar_preparacion("Hora estimada", ["Se ve"], 4)  # incumple: lista no vacía


def test_error_del_registro_llega_como_error(servidor):
    with pytest.raises(ValueError, match="2030-01-01"):
        servidor.leer_acta("2030-01-01")


def test_cliente_stdio_recibe_is_error_con_argumentos_invalidos():
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client

    async def sesion():
        parametros = StdioServerParameters(command=sys.executable, args=[str(RUTA_SERVIDOR)])
        async with stdio_client(parametros) as (lectura, escritura):
            async with ClientSession(lectura, escritura) as cliente:
                await cliente.initialize()
                herramientas = {h.name for h in (await cliente.list_tools()).tools}
                malo = await cliente.call_tool("leer_acta", {"fecha": "../../.env"})
                bueno = await cliente.call_tool("exposicion_riesgo", {"probabilidad": 5, "impacto": 3})
                recursos = [str(r.uri) for r in (await cliente.list_resources()).resources]
                return herramientas, malo, bueno, recursos

    herramientas, malo, bueno, recursos = asyncio.run(sesion())
    assert "crear_historia" not in herramientas and "leer_acta" in herramientas
    assert malo.is_error
    assert not bueno.is_error and "15" in bueno.content[0].text
    assert recursos == ["pmo://actas"]
