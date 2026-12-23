"""Comprueba desde el PC del profesor las APIs desplegadas por los alumnos.

Uso:
    python comprobar_despliegues.py alumnos_vps.csv

El CSV tiene cabecera nombre,ip (la IP pública de cada alumno). El script
llama a / y a /salud en el puerto 8000 y muestra una tabla con el resultado.
Solo usa la librería estándar.
"""

import csv
import json
import sys
import urllib.request

PUERTO = 8000
ESPERA = 5  # segundos


def consultar(ip: str, ruta: str) -> dict:
    with urllib.request.urlopen(f"http://{ip}:{PUERTO}{ruta}", timeout=ESPERA) as r:
        return json.load(r)


def comprobar(nombre: str, ip: str) -> dict:
    fila = {"nombre": nombre, "ip": ip, "estado": "", "saludo": "", "arquitectura": ""}
    try:
        fila["saludo"] = consultar(ip, "/")["mensaje"]
        salud = consultar(ip, "/salud")
        fila["estado"] = "OK" if salud.get("estado") == "ok" else "respuesta rara"
        fila["arquitectura"] = salud.get("arquitectura", "")
    except Exception as error:  # cualquier fallo de red cuenta como no accesible
        fila["estado"] = f"NO ACCESIBLE ({type(error).__name__})"
    return fila


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    with open(sys.argv[1], encoding="utf-8-sig", newline="") as f:
        filas = [comprobar(r["nombre"].strip(), r["ip"].strip()) for r in csv.DictReader(f)]
    ancho = max(len(f["nombre"]) for f in filas)
    for f in filas:
        print(f"{f['nombre']:<{ancho}}  {f['ip']:<15}  {f['estado']:<28}  {f['arquitectura']:<8}  {f['saludo']}")
    print(f"\n{sum(f['estado'] == 'OK' for f in filas)} de {len(filas)} accesibles")


if __name__ == "__main__":
    main()
