"""Adaptador MCP local. La autorización se inyecta desde el host de confianza."""
from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from soluciones_profesor.sesion_09.practica.nucleo import ocultar_datos_personales


def servidor(nombre, registro, confirmar=None):
    app = MCPServer(nombre)

    def publicar(clave, funcion, modelo, descripcion, efecto):
        def invocar(datos: modelo) -> str:
            args = datos.model_dump()
            if efecto and (confirmar is None or confirmar(clave, args.copy()) is not True):
                raise ToolError("Se requiere confirmación humana local")
            try:
                resultado = funcion(**args)
            except Exception:
                raise ToolError("Operación rechazada o servicio no disponible") from None
            return ocultar_datos_personales(str(resultado))[0]
        app.add_tool(invocar, name=clave, description=descripcion)

    for clave, ficha in registro.herramientas.items():
        publicar(clave, *ficha)
    return app
