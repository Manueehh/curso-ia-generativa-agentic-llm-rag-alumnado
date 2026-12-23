"""Tests de la API. En el servidor: pytest -q"""

import pytest
from fastapi.testclient import TestClient

import main


@pytest.fixture
def cliente():
    main._incidencias.clear()
    return TestClient(main.app)


def test_inicio(cliente):
    r = cliente.get("/")
    assert r.status_code == 200
    assert "Hola" in r.json()["mensaje"]


def test_salud(cliente):
    datos = cliente.get("/salud").json()
    assert datos["estado"] == "ok"
    assert datos["arquitectura"]


def test_crear_y_listar(cliente):
    r = cliente.post("/incidencias", json={"titulo": "Impresora", "prioridad": 2})
    assert r.status_code == 201
    assert r.json()["id"] == 1
    cliente.post("/incidencias", json={"titulo": "Servidor caído", "prioridad": 1})
    titulos = [i["titulo"] for i in cliente.get("/incidencias").json()]
    assert titulos == ["Servidor caído", "Impresora"]


def test_validacion(cliente):
    r = cliente.post("/incidencias", json={"titulo": "x", "prioridad": 7})
    assert r.status_code == 422


def test_cerrar(cliente):
    cliente.post("/incidencias", json={"titulo": "Correo", "prioridad": 3})
    assert cliente.patch("/incidencias/1/cerrar").json()["abierta"] is False
    assert cliente.get("/incidencias", params={"solo_abiertas": True}).json() == []
    assert cliente.patch("/incidencias/99/cerrar").status_code == 404
