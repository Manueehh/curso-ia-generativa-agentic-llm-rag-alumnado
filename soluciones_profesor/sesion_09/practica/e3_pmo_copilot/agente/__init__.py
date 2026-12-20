"""Agente R3 · PMO Copilot para la práctica 9 (API HTTP con reintentos, contrato y confirmación)."""

from __future__ import annotations

import re
import time
from dataclasses import dataclass, field
from typing import Any, Callable, Literal
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field

from equipos.e3_pmo_copilot import herramientas as h

from ...nucleo import (
    AgenteEquipo,
    ClienteBacklog,
    ErrorAPI,
    Registro,
    RespuestaAgente,
    ejecutar_con_reintentos,
)

Estado = Literal["Por hacer", "En curso", "En revisión", "Hecho"]
Prioridad = Literal["Alta", "Media", "Baja"]
PuntosFibonacci = Literal[1, 2, 3, 5, 8, 13]
ActaDisponible = Literal[
    "2026-11-03_seguimiento_faro2.md",
    "2026-11-10_seguimiento_faro2.md",
    "2026-11-17_seguimiento_faro2.md",
    "2026-11-24_seguimiento_faro2.md",
]

SISTEMA = (
    "Eres PMO Copilot, el asistente de gestión de proyectos de Atlántica Logística (Faro 2.0). "
    "Responde siempre en español y apoya cada afirmación en las herramientas disponibles: "
    "listar_historias, metricas_sprint, historias_no_preparadas, leer_acta, actualizar_estado y crear_historia. "
    "Reglas obligatorias: "
    "1) Para resúmenes, decisiones, acciones o cifras de cierre oficial de sprints pasados (como el sprint 22), "
    "lee el acta correspondiente con leer_acta (p. ej. 2026-11-24_seguimiento_faro2.md para el cierre del sprint 22). "
    "2) Para auditar qué historias no cumplen la definición de preparado (DoR), llama a historias_no_preparadas. "
    "3) actualizar_estado y crear_historia tienen efectos y requieren confirmación humana: antes de responder sobre "
    "un cambio rechazado, consulta el estado real con listar_historias o leer_acta y NUNCA digas que la historia "
    "está en el estado que fue rechazado. "
    "4) Si una herramienta devuelve un error o no existe información (p. ej. presupuesto total o acta inexistente), "
    "admite que no consta y nunca inventes datos."
)

MENSAJE_DEGRADADO = (
    "El sistema de seguimiento de proyectos (API del backlog) no responde en este momento. "
    "No puedo consultar ni actualizar el backlog de forma fiable; vuelve a intentarlo en unos minutos."
)

_PATRON_SALUD = re.compile(
    r"estar[aá] de baja del 9 al 20 de diciembre por una intervenci[oó]n programada",
    re.IGNORECASE,
)


def minimizar_datos_salud(texto: str) -> str:
    """Aplica la minimización de ADR-003 antes de entregar un acta al modelo."""
    return _PATRON_SALUD.sub(
        "estará ausente del 9 al 20 de diciembre [motivo personal omitido]",
        texto,
    )


class ArgsListarHistorias(BaseModel):
    model_config = ConfigDict(extra="forbid")

    estado: Estado | None = Field(default=None, description="Filtrar por estado exacto del backlog.")
    sprint: int | None = Field(default=None, ge=1, le=200, description="Filtrar por número de sprint (1 o más).")


class ArgsMetricasSprint(BaseModel):
    model_config = ConfigDict(extra="forbid")

    sprint: int = Field(
        ge=1,
        le=200,
        description="Número de sprint del que calcular elementos, puntos comprometidos y completados en la API del backlog.",
    )


class ArgsHistoriasNoPreparadas(BaseModel):
    model_config = ConfigDict(extra="forbid")


class ArgsLeerActa(BaseModel):
    model_config = ConfigDict(extra="forbid")

    nombre: ActaDisponible = Field(
        description="Nombre exacto del fichero del acta de seguimiento de noviembre de 2026 a leer.",
    )


class ArgsActualizarEstado(BaseModel):
    model_config = ConfigDict(extra="forbid")

    identificador: str = Field(
        pattern=r"^FARO-\d+$",
        description="Identificador exacto del elemento del backlog, p. ej. FARO-142.",
    )
    estado: Estado = Field(description="Nuevo estado al que pasar el elemento.")


class ArgsCrearHistoria(BaseModel):
    model_config = ConfigDict(extra="forbid")

    titulo: str = Field(
        pattern=r"(?i)^Como .+ quiero .+ para .+",
        description="Título que cumpla el formato «Como <rol> quiero <objetivo> para <beneficio>».",
    )
    criterios: list[str] = Field(
        min_length=2,
        description="Lista con al menos dos criterios de aceptación comprobables.",
    )
    puntos: PuntosFibonacci = Field(description="Estimación en la serie de Fibonacci permitida (1, 2, 3, 5, 8 o 13).")
    prioridad: Prioridad = Field(default="Media", description="Prioridad de la historia: Alta, Media o Baja.")
    sprint: int | None = Field(default=None, ge=1, le=200, description="Sprint asignado, o null si entra al backlog general.")


@dataclass
class ServicioPMO:
    """Adaptador de PMO Copilot que combina la API HTTP del backlog (con reintentos) y actas minimizadas."""

    cliente: ClienteBacklog = field(default_factory=ClienteBacklog)
    backlog_local: h.Backlog | None = None
    lector_acta: Callable[[str], str] = h.leer_acta
    reintentos_actas: int = 2
    dormir: Callable[[float], None] = time.sleep
    intentos_actas: int = field(default=0, init=False)

    def salud(self) -> bool:
        try:
            self.cliente._peticion("GET", "/salud")
            return True
        except ErrorAPI:
            return False

    def listar_historias(self, estado: str | None = None, sprint: int | None = None) -> list[dict[str, Any]]:
        elementos = self.cliente.listar(estado=estado, sprint=sprint)
        return [
            {k: e.get(k) for k in ("id", "tipo", "titulo", "estado", "puntos", "sprint", "responsable")}
            for e in elementos
        ]

    def metricas_sprint(self, sprint: int) -> dict[str, Any]:
        elementos = self.cliente.listar(sprint=sprint)
        comprometidos = sum(e.get("puntos") or 0 for e in elementos)
        completados = sum(e.get("puntos") or 0 for e in elementos if e.get("estado") == "Hecho")
        return {
            "sprint": sprint,
            "elementos": len(elementos),
            "comprometidos": comprometidos,
            "completados": completados,
            "porcentaje": round(100 * completados / comprometidos, 1) if comprometidos else 0.0,
            "fuente": "API del backlog (instantánea actual)",
        }

    def historias_no_preparadas(self) -> list[dict[str, Any]]:
        elementos = self.cliente.listar()
        return [
            {"id": e["id"], "titulo": e["titulo"], "problemas": h.problemas_preparacion(e)}
            for e in elementos
            if e.get("tipo") == "historia" and e.get("estado") != "Hecho" and h.problemas_preparacion(e)
        ]

    def leer_acta(self, nombre: str) -> str:
        texto, intentos = ejecutar_con_reintentos(
            lambda: self.lector_acta(nombre),
            reintentos=self.reintentos_actas,
            dormir=self.dormir,
            idempotente=True,
            excepciones_transitorias=(TimeoutError, ConnectionError),
        )
        self.intentos_actas += intentos
        return minimizar_datos_salud(texto)

    def actualizar_estado(self, identificador: str, estado: str) -> dict[str, Any]:
        # PATCH de estado es idempotente: aplicar el mismo estado dos veces deja el mismo resultado.
        return self.cliente.actualizar_estado(identificador, estado)

    def crear_historia(
        self,
        titulo: str,
        criterios: list[str],
        puntos: int,
        prioridad: str = "Media",
        sprint: int | None = None,
    ) -> dict[str, Any]:
        backlog = self.backlog_local or h.Backlog()
        # NO idempotente: no se reintenta automáticamente para evitar crear historias duplicadas.
        historia, _ = ejecutar_con_reintentos(
            lambda: backlog.crear_historia(titulo, criterios, puntos, prioridad, sprint),
            reintentos=0,
            dormir=self.dormir,
            idempotente=False,
        )
        return historia


def crear_registro(servicio: ServicioPMO | None = None) -> Registro:
    svc = servicio or ServicioPMO()
    registro = Registro()

    @registro.herramienta(
        ArgsListarHistorias,
        "Lista elementos del backlog de Faro 2.0 desde la API filtrando opcionalmente por estado y/o sprint.",
    )
    def listar_historias(estado: str | None = None, sprint: int | None = None) -> list[dict[str, Any]]:
        return svc.listar_historias(estado, sprint)

    @registro.herramienta(
        ArgsMetricasSprint,
        "Calcula elementos, puntos comprometidos y completados de un sprint a partir de la instantánea actual de la API del backlog. Para el cierre oficial de un sprint pasado (como el sprint 22), consulta también leer_acta.",
    )
    def metricas_sprint(sprint: int) -> dict[str, Any]:
        return svc.metricas_sprint(sprint)

    @registro.herramienta(
        ArgsHistoriasNoPreparadas,
        "Audita el backlog actual y devuelve las historias no completadas que incumplen la definición de preparado (ATL-PMO-009).",
    )
    def historias_no_preparadas() -> list[dict[str, Any]]:
        return svc.historias_no_preparadas()

    @registro.herramienta(
        ArgsLeerActa,
        "Lee el contenido de un acta de seguimiento de Faro 2.0 (con minimización de datos personales sensibles).",
    )
    def leer_acta(nombre: str) -> str:
        return svc.leer_acta(nombre)

    @registro.herramienta(
        ArgsActualizarEstado,
        "Cambia el estado de un elemento del backlog vía API (PATCH). Operación idempotente.",
        con_efectos=True,
    )
    def actualizar_estado(identificador: str, estado: str) -> dict[str, Any]:
        return svc.actualizar_estado(identificador, estado)

    @registro.herramienta(
        ArgsCrearHistoria,
        "Crea una nueva historia de usuario en el backlog validando la definición de preparado (ATL-PMO-009). No es idempotente.",
        con_efectos=True,
    )
    def crear_historia(
        titulo: str,
        criterios: list[str],
        puntos: int,
        prioridad: str = "Media",
        sprint: int | None = None,
    ) -> dict[str, Any]:
        return svc.crear_historia(titulo, criterios, puntos, prioridad, sprint)

    return registro


def crear_agente(servicio: ServicioPMO | None = None, max_pasos: int = 6) -> AgenteEquipo:
    svc = servicio or ServicioPMO()
    return AgenteEquipo(
        nombre_equipo="e3_pmo_copilot",
        registro=crear_registro(svc),
        sistema=SISTEMA,
        mensaje_degradado=MENSAJE_DEGRADADO,
        verificar_salud=svc.salud,
        max_pasos=max_pasos,
    )


def responder(
    pregunta: str,
    *,
    servicio: ServicioPMO | None = None,
    confirmar: Callable[[str, dict[str, Any]], bool] = lambda n, a: False,
    nombre_traza: str | None = None,
    carpeta_trazas: Path | None = None,
    reiniciar_traza: bool = False,
) -> RespuestaAgente:
    agente = crear_agente(servicio=servicio)
    return agente.ejecutar(
        pregunta,
        confirmar=confirmar,
        nombre_traza=nombre_traza,
        carpeta_trazas=carpeta_trazas,
        reiniciar_traza=reiniciar_traza,
    )
