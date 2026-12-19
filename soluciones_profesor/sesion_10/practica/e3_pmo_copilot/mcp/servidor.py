from soluciones_profesor.sesion_09.practica.e3_pmo_copilot.agente import crear_registro
from ...transporte import servidor

app = servidor("e3_pmo_copilot", crear_registro())

if __name__ == "__main__":
    app.run(transport="stdio")
