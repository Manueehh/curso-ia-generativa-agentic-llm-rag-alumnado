from soluciones_profesor.sesion_09.practica.e2_infrapilot.agente import crear_registro
from ...transporte import servidor

app = servidor("e2_infrapilot", crear_registro())

if __name__ == "__main__":
    app.run(transport="stdio")
