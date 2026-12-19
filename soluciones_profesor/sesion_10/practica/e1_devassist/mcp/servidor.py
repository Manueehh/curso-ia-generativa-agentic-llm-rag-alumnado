from soluciones_profesor.sesion_09.practica.e1_devassist.agente import crear_registro
from ...transporte import servidor

app = servidor("e1_devassist", crear_registro())

if __name__ == "__main__":
    app.run(transport="stdio")
