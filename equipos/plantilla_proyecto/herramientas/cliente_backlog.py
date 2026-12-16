"""Cliente HTTP del sistema de seguimiento de proyectos (API del backlog) · práctica 9.

Parte de nuestra solución del ejercicio 2 de la sesión 9, copiada aquí para que el proyecto no dependa de
los ficheros personales de ejercicios (lección de la práctica 7). Añade lo que pide el reto 1:

- **Timeout** por petición (``tiempo_maximo``, 5 s por defecto).
- **Reintentos** con espera exponencial (0,5 s → 1 s → 2 s) solo en errores transitorios: 429, 5xx y
  errores de red o de timeout. Un 400, 401, 404 o 422 no se reintenta: repetirlo daría lo mismo.
- **Errores tipados**: ``ErrorAPI`` (respuesta definitiva del servidor) y ``ServicioNoDisponible``
  (reintentos agotados), para que las herramientas den al modelo un mensaje distinto en cada caso y el
  agente pueda **degradar sin inventar**.

Todas las operaciones que reintenta son idempotentes: ``GET`` y ``PATCH`` con el estado final (poner
«Hecho» dos veces deja la historia igual que una vez). Por eso el reintento no duplica efectos.

Arranque de la API simulada (desde la raíz del curso): ``python -m comun.api_backlog --reiniciar``.
URL y clave: ``API_BACKLOG_URL`` y ``API_BACKLOG_CLAVE`` en el ``.env`` (valores por defecto del curso).
"""

from __future__ import annotations

import os
import time
from typing import Any, Callable

import httpx

URL_POR_DEFECTO = "http://127.0.0.1:8765"
CLAVE_POR_DEFECTO = "clave-curso"
TIEMPO_MAXIMO = 5.0
REINTENTOS = 3
CODIGOS_TRANSITORIOS = {429, 500, 502, 503, 504}


class ErrorAPI(Exception):
    """Respuesta de error definitiva de la API (``codigo`` HTTP y ``detalle`` del campo «error»)."""

    def __init__(self, codigo: int | None, detalle: str) -> None:
        super().__init__(f"{codigo}: {detalle}" if codigo else detalle)
        self.codigo, self.detalle = codigo, detalle


class ServicioNoDisponible(ErrorAPI):
    """La API no respondió bien tras agotar los reintentos (red caída, timeout o 5xx repetidos)."""

    def __init__(self, codigo: int | None, detalle: str, intentos: int) -> None:
        super().__init__(codigo, detalle)
        self.intentos = intentos


def espera_exponencial(intento: int, base: float = 0.5, maximo: float = 8.0) -> float:
    """Segundos de espera antes del reintento ``intento`` (1, 2, 3…): base × 2^(intento−1), sin superar ``maximo``."""
    return min(base * 2 ** (intento - 1), maximo)


class ClienteBacklog:
    """Cliente de la API REST del backlog. ``transporte`` y ``dormir`` se sustituyen en las pruebas."""

    def __init__(self, url: str | None = None, clave: str | None = None, tiempo_maximo: float = TIEMPO_MAXIMO,
                 reintentos: int = REINTENTOS, transporte: httpx.BaseTransport | None = None,
                 dormir: Callable[[float], None] = time.sleep) -> None:
        self.url = url or os.getenv("API_BACKLOG_URL", URL_POR_DEFECTO)
        self.http = httpx.Client(base_url=self.url, timeout=tiempo_maximo, transport=transporte,
                                 headers={"X-Api-Key": clave or os.getenv("API_BACKLOG_CLAVE", CLAVE_POR_DEFECTO)})
        self.tiempo_maximo, self.reintentos, self.dormir = tiempo_maximo, reintentos, dormir
        self.intentos_realizados = 0  # todas las peticiones enviadas, reintentos incluidos
        self.reintentos_realizados = 0

    def _peticion(self, metodo: str, ruta: str, **opciones: Any) -> Any:
        """Petición con reintentos. Devuelve el JSON o lanza ``ErrorAPI`` / ``ServicioNoDisponible``."""
        ultimo_codigo: int | None = None
        ultimo_detalle = ""
        for intento in range(self.reintentos + 1):
            if intento:
                self.reintentos_realizados += 1
                self.dormir(espera_exponencial(intento))
            self.intentos_realizados += 1
            try:
                respuesta = self.http.request(metodo, ruta, **opciones)
            except httpx.TransportError as error:  # incluye ConnectError y los timeouts
                ultimo_codigo, ultimo_detalle = None, f"sin respuesta del servidor ({type(error).__name__})"
                continue
            if respuesta.is_success:
                return respuesta.json()
            try:
                detalle = respuesta.json().get("error") or respuesta.text
            except (ValueError, AttributeError):
                detalle = respuesta.text
            if respuesta.status_code not in CODIGOS_TRANSITORIOS:
                raise ErrorAPI(respuesta.status_code, detalle)
            ultimo_codigo, ultimo_detalle = respuesta.status_code, detalle
        raise ServicioNoDisponible(ultimo_codigo, ultimo_detalle, self.reintentos + 1)

    def salud(self) -> bool:
        """True si ``GET /salud`` responde (con reintentos)."""
        try:
            self._peticion("GET", "/salud")
        except ErrorAPI:
            return False
        return True

    def listar(self, estado: str | None = None, sprint: int | None = None) -> list[dict]:
        """``GET /historias`` con los filtros que no sean None."""
        filtros = {clave: valor for clave, valor in (("estado", estado), ("sprint", sprint)) if valor is not None}
        return self._peticion("GET", "/historias", params=filtros)

    def obtener(self, identificador: str) -> dict:
        return self._peticion("GET", f"/historias/{identificador}")

    def actualizar_estado(self, identificador: str, estado: str) -> dict:
        """``PATCH /historias/<id>`` con ``{"estado": estado}``. Idempotente: se puede reintentar."""
        return self._peticion("PATCH", f"/historias/{identificador}", json={"estado": estado})
