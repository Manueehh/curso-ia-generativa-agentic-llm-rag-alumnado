"""Sesión 8 - Ejercicio 3: memoria y estado de un agente."""

from __future__ import annotations

import math
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from comun import llm  # noqa: E402


def tokens_aproximados(mensajes: list[dict[str, Any]]) -> int:
    """Estimación rápida: palabras de todos los contenidos × 1,5, redondeado hacia arriba (int)."""
    palabras = sum(len(str(mensaje.get("content") or "").split()) for mensaje in mensajes)
    return math.ceil(palabras * 1.5)


class MemoriaVentana:
    """Memoria de corto plazo: conserva el mensaje de sistema y los últimos ``max_mensajes`` mensajes."""

    def __init__(self, sistema: str, max_mensajes: int = 6) -> None:
        self.sistema = {"role": "system", "content": sistema}
        self.max_mensajes = max_mensajes
        self.mensajes: list[dict[str, Any]] = []

    def agregar(self, rol: str, contenido: str) -> None:
        self.mensajes.append({"role": rol, "content": contenido})

    def contexto(self) -> list[dict[str, Any]]:
        """Sistema + últimos ``max_mensajes``. Si el primero de la ventana es de rol ``assistant``,
        se descarta para que el contexto empiece siempre por un mensaje del usuario."""
        recientes = self.mensajes[-self.max_mensajes:] if self.max_mensajes > 0 else []
        while recientes and recientes[0].get("role") == "assistant":
            recientes = recientes[1:]
        return [dict(self.sistema), *recientes]


class MemoriaResumen(MemoriaVentana):
    """Cuando el historial supera ``umbral_tokens``, resume con el LLM todo menos los ``conservar`` últimos
    mensajes y guarda el resumen, que se añade al mensaje de sistema."""

    def __init__(self, sistema: str, umbral_tokens: int = 800, conservar: int = 4) -> None:
        super().__init__(sistema, max_mensajes=10_000)
        self.umbral_tokens, self.conservar = umbral_tokens, conservar
        self.resumen = ""

    def compactar(self) -> bool:
        """Si hace falta, resume y recorta. Devuelve True si ha compactado.

        El prompt de resumen incluye el resumen anterior (si lo hay) y los mensajes antiguos
        como líneas «rol: contenido». El nuevo resumen sustituye al anterior.
        """
        if tokens_aproximados(self.mensajes) <= self.umbral_tokens:
            return False

        if self.conservar > 0:
            antiguos = self.mensajes[:-self.conservar]
            recientes = self.mensajes[-self.conservar:]
        else:
            antiguos = self.mensajes
            recientes = []
        if not antiguos:
            return False

        partes = []
        if self.resumen:
            partes.append(f"Resumen anterior: {self.resumen}")
        partes.extend(f"{mensaje.get('role', '')}: {mensaje.get('content') or ''}" for mensaje in antiguos)
        prompt = (
            "Resume la conversación conservando los hechos, preferencias y datos útiles para continuar.\n"
            + "\n".join(partes)
        )
        self.resumen = llm.chat(prompt)
        self.mensajes = list(recientes)
        return True

    def contexto(self) -> list[dict[str, Any]]:
        """Como la ventana, pero con «Resumen de la conversación anterior: …» al final del mensaje de sistema."""
        contexto = super().contexto()
        if self.resumen:
            contexto[0]["content"] = (
                f"{contexto[0]['content']}\nResumen de la conversación anterior: {self.resumen}"
            )
        return contexto


@dataclass
class EstadoPeticion:
    """Estado estructurado de una petición de entorno (memoria de trabajo del agente InfraPilot)."""

    proyecto: str | None = None
    entorno: str | None = None
    centro_coste: str | None = None
    recursos: list[str] = field(default_factory=list)
    aprobada: bool = False

    OBLIGATORIOS = ("proyecto", "entorno", "centro_coste", "recursos")

    def faltan(self) -> list[str]:
        """Campos obligatorios vacíos (None, "" o lista vacía), en el orden de ``OBLIGATORIOS``."""
        return [
            nombre for nombre in self.OBLIGATORIOS
            if not getattr(self, nombre)
        ]

    def actualizar(self, **datos: Any) -> list[str]:
        """Actualiza solo los campos conocidos con valores no vacíos y devuelve los nombres actualizados.
        ``entorno`` solo admite «dev», «pre» o «pro» (si no, ``ValueError``). Los recursos se añaden
        a los existentes sin duplicar."""
        conocidos = {"proyecto", "entorno", "centro_coste", "recursos", "aprobada"}
        entorno = datos.get("entorno")
        if entorno not in (None, "") and (not isinstance(entorno, str) or entorno not in {"dev", "pre", "pro"}):
            raise ValueError("entorno debe ser dev, pre o pro")

        actualizados = []
        for nombre, valor in datos.items():
            if nombre not in conocidos or valor is None or valor == "" or valor == []:
                continue
            if nombre == "recursos":
                nuevos = [recurso for recurso in valor if recurso not in self.recursos]
                if nuevos:
                    self.recursos.extend(nuevos)
                    actualizados.append(nombre)
            else:
                setattr(self, nombre, valor)
                actualizados.append(nombre)
        return actualizados

    def como_texto(self) -> str:
        """Resumen para el prompt: «proyecto=faro · entorno=pre · centro_coste=? · recursos=vm_linux, red_base · aprobada=no»."""
        proyecto = self.proyecto or "?"
        entorno = self.entorno or "?"
        centro_coste = self.centro_coste or "?"
        recursos = ", ".join(self.recursos) or "?"
        aprobada = "si" if self.aprobada else "no"
        return (
            f"proyecto={proyecto} · entorno={entorno} · centro_coste={centro_coste} · "
            f"recursos={recursos} · aprobada={aprobada}"
        )
