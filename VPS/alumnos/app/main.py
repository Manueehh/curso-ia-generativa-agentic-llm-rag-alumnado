"""API mínima para la práctica de despliegue en un VPS.

Arranque en local:      uvicorn main:app --reload
Arranque en el servidor: uvicorn main:app --host 0.0.0.0 --port 8000
Documentación interactiva: http://<host>:8000/docs
"""

import os
import platform
import socket
from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

AUTOR = os.environ.get("AUTOR_PRACTICA", "alumno sin nombre")

app = FastAPI(title="API de incidencias del curso", version="1.0")


class IncidenciaNueva(BaseModel):
    titulo: str = Field(min_length=3, max_length=100)
    prioridad: int = Field(ge=1, le=3, description="1 alta, 2 media, 3 baja")


class Incidencia(IncidenciaNueva):
    id: int
    abierta: bool = True
    creada: datetime


# Almacén en memoria: se vacía cada vez que se reinicia el servicio.
_incidencias: dict[int, Incidencia] = {}


@app.get("/")
def inicio() -> dict:
    return {"mensaje": f"Hola desde el servidor de {AUTOR}", "docs": "/docs"}


@app.get("/salud")
def salud() -> dict:
    """Comprobación rápida de que el servicio responde y dónde se ejecuta."""
    return {
        "estado": "ok",
        "servidor": socket.gethostname(),
        "arquitectura": platform.machine(),
        "python": platform.python_version(),
        "hora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }


@app.get("/incidencias")
def listar(solo_abiertas: bool = False) -> list[Incidencia]:
    datos = sorted(_incidencias.values(), key=lambda i: (i.prioridad, i.id))
    return [i for i in datos if i.abierta] if solo_abiertas else datos


@app.post("/incidencias", status_code=201)
def crear(nueva: IncidenciaNueva) -> Incidencia:
    nuevo_id = max(_incidencias, default=0) + 1
    incidencia = Incidencia(id=nuevo_id, creada=datetime.now(timezone.utc), **nueva.model_dump())
    _incidencias[nuevo_id] = incidencia
    return incidencia


@app.patch("/incidencias/{id_incidencia}/cerrar")
def cerrar(id_incidencia: int) -> Incidencia:
    if id_incidencia not in _incidencias:
        raise HTTPException(status_code=404, detail="No existe esa incidencia")
    incidencia = _incidencias[id_incidencia]
    incidencia.abierta = False
    return incidencia
