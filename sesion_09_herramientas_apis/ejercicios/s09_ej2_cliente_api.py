"""Sesión 9 - Ejercicio 2: cliente de API robusto (timeouts, reintentos y errores).

Arranca antes la API simulada en otra terminal:
    python -m comun.api_backlog --fallos 0.3
y ejecuta:
    python sesion_09_herramientas_apis/ejercicios/s09_ej2_cliente_api.py
"""

from __future__ import annotations

import os
import time
from typing import Any, Callable

import httpx

URL_API = os.getenv("API_BACKLOG_URL", "http://127.0.0.1:8765")
CODIGOS_TRANSITORIOS = {429, 500, 502, 503, 504}


class ErrorAPI(Exception):
    """Error de la API con código HTTP (None si no hubo respuesta) y detalle."""

    def __init__(self, codigo: int | None, detalle: str) -> None:
        super().__init__(f"{codigo}: {detalle}" if codigo else detalle)
        self.codigo, self.detalle = codigo, detalle


def espera_exponencial(intento: int, base: float = 0.5, maximo: float = 8.0) -> float:
    """Segundos de espera antes del reintento ``intento`` (1, 2, 3…): base × 2^(intento−1), sin superar ``maximo``."""
    return min(base * 2 ** (intento - 1), maximo)


class ClienteBacklog:
    def __init__(self, url: str = URL_API, clave: str | None = None, tiempo_maximo: float = 5.0, reintentos: int = 3,
                 transporte: httpx.BaseTransport | None = None, dormir: Callable[[float], None] = time.sleep) -> None:
        self.http = httpx.Client(base_url=url, timeout=tiempo_maximo, transport=transporte,
                                 headers={"X-Api-Key": clave or os.getenv("API_BACKLOG_CLAVE", "clave-curso")})
        self.reintentos, self.dormir = reintentos, dormir
        self.intentos_realizados = 0

    def _peticion(self, metodo: str, ruta: str, **opciones: Any) -> Any:
        """Hace la petición con reintentos y devuelve el JSON.

        - Respuesta 2xx → devuelve ``respuesta.json()``.
        - Código transitorio (``CODIGOS_TRANSITORIOS``) o ``httpx.TransportError`` (incluye timeouts):
          reintenta hasta ``reintentos`` veces, esperando ``espera_exponencial(n)`` con ``self.dormir``.
          Si se agotan, lanza ``ErrorAPI`` con el último código (None si fue de transporte).
        - Otro código 4xx/5xx → ``ErrorAPI`` inmediato con el campo «error» del JSON (o el texto).
        ``self.intentos_realizados`` cuenta todas las peticiones enviadas.
        """
        reintento = 0
        while True:
            self.intentos_realizados += 1
            try:
                respuesta = self.http.request(metodo, ruta, **opciones)
            except httpx.TransportError as error:  # sin respuesta: conexión, timeout...
                codigo, detalle = None, f"Error de conexión: {type(error).__name__}: {error}"
            else:
                if respuesta.is_success:
                    return respuesta.json()
                codigo, detalle = respuesta.status_code, self._detalle(respuesta)
                if codigo not in CODIGOS_TRANSITORIOS:
                    raise ErrorAPI(codigo, detalle)  # definitivo: no tiene sentido reintentar
            if reintento >= self.reintentos:
                raise ErrorAPI(codigo, detalle)  # se acabaron los reintentos
            reintento += 1
            self.dormir(espera_exponencial(reintento))

    @staticmethod
    def _detalle(respuesta: httpx.Response) -> str:
        """Campo «error» del JSON de la respuesta o, si no lo hay, el texto."""
        try:
            cuerpo = respuesta.json()
        except ValueError:
            return respuesta.text
        if isinstance(cuerpo, dict) and "error" in cuerpo:
            return str(cuerpo["error"])
        return respuesta.text

    def listar(self, estado: str | None = None, sprint: int | None = None) -> list[dict]:
        """``GET /historias`` con los filtros que no sean None como parámetros de consulta."""
        filtros = {clave: valor for clave, valor in {"estado": estado, "sprint": sprint}.items() if valor is not None}
        return self._peticion("GET", "/historias", params=filtros)

    def obtener(self, identificador: str) -> dict:
        return self._peticion("GET", f"/historias/{identificador}")

    def actualizar_estado(self, identificador: str, estado: str) -> dict:
        """``PATCH /historias/<id>`` con el cuerpo JSON ``{"estado": estado}``."""
        return self._peticion("PATCH", f"/historias/{identificador}", json={"estado": estado})


if __name__ == "__main__":
    cliente = ClienteBacklog()
    try:
        historias = cliente.listar(sprint=23)
        print(f"{len(historias)} historias del sprint 23 en {cliente.intentos_realizados} intentos")
        print(cliente.obtener("FARO-142")["titulo"])
        cliente.obtener("FARO-999")
    except ErrorAPI as error:
        print("ErrorAPI:", error.codigo, error.detalle)