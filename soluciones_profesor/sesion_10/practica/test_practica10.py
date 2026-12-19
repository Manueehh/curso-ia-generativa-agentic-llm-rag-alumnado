import asyncio
import json
import sys
import pytest
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from soluciones_profesor.sesion_10.practica.evaluar import BASE, EQUIPOS
from soluciones_profesor.sesion_10.practica.motor import construir
from importlib import import_module

PKG = "soluciones_profesor.sesion_10.practica"


@pytest.mark.parametrize("equipo", EQUIPOS)
def test_reproducir(equipo):
    ejecutar = import_module(f"{PKG}.{equipo}.agente.flujo").ejecutar
    casos = json.loads((BASE / equipo / "docs/trazas.json").read_text(encoding="utf8"))
    assert len(casos) == 5
    for caso in casos:
        nueva = ejecutar(caso["entrada"])
        assert nueva["respuesta"] == caso["respuesta"]
        assert len(nueva["pasos"]) <= 5


def test_tope():
    def inicial(q):
        return {}

    def generar(d, error):
        return "borrador"

    def comprobar(d, texto):
        return "incompleto"

    salida = construir(inicial, generar, comprobar)("consulta")
    assert len(salida["pasos"]) == 5
    assert "Revisión manual" in salida["respuesta"]


@pytest.mark.parametrize("equipo,total", zip(EQUIPOS, [4, 5, 6]))
def test_transporte(equipo, total):
    async def probar():
        params = StdioServerParameters(command=sys.executable, args=["-m", f"{PKG}.{equipo}.mcp.servidor"],
                                       cwd=str(BASE.parents[2]))
        async with stdio_client(params) as canales, ClientSession(*canales) as cliente:
            await cliente.initialize()
            herramientas = (await cliente.list_tools()).tools
            assert len(herramientas) == total
            invalida = await cliente.call_tool(herramientas[0].name, {"datos": {"extra": True}})
            assert invalida.is_error
            if equipo.startswith("e1"):
                valido = await cliente.call_tool("calcular_tarifa", {"datos": dict(tipo="rigido", km=120,
                                                  kg=1500, cliente="Nortia", urgente=True)})
                assert "149.0" in valido.content[0].text
                ruta = await cliente.call_tool("leer_fichero", {"datos": {"ruta": "../privado.py"}})
                assert ruta.is_error
            elif equipo.startswith("e2"):
                valido = await cliente.call_tool("consultar_catalogo", {"datos": {"modulo": "red_base"}})
                assert "red_base" in valido.content[0].text
            else:
                cambio = await cliente.call_tool("actualizar_estado", {"datos": dict(identificador="FARO-142",
                                                                                    estado="Hecho")})
                assert cambio.is_error and "confirmación" in cambio.content[0].text
    asyncio.run(probar())
