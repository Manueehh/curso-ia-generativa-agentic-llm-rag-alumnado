"""Agente R1 · DevAssist para la práctica 9 (herramientas validadas, permisos y resiliencia)."""

from __future__ import annotations

import ast
import subprocess
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from equipos.e1_devassist import herramientas as h

from ...nucleo import AgenteEquipo, ErrorServicio, Registro, RespuestaAgente, ejecutar_con_reintentos

Vehiculo = Literal["furgoneta", "rigido", "trailer", "frigorifico"]

SISTEMA = (
    "Eres DevAssist, el asistente de ingeniería de software de Atlántica Logística. "
    "Responde siempre en español y apoya tus respuestas en las herramientas disponibles: "
    "leer_fichero, comprobar_estilo, calcular_tarifa y ejecutar_pruebas. "
    "Reglas obligatorias: "
    "1) Si la petición es ambigua y el usuario NO menciona ningún fichero, módulo ni función concreta "
    "(por ejemplo «Revisa mi código antes de la merge request»), NO llames a ninguna herramienta ni asumas "
    "un fichero por defecto: responde pidiendo aclaración (qué fichero, función o merge request revisar). "
    "2) Para calcular cualquier importe de envío llama siempre a calcular_tarifa (nunca calcules precios de cabeza). "
    "3) Antes de escribir o ejecutar pruebas pytest con ejecutar_pruebas, lee el fichero correspondiente con "
    "leer_fichero para usar los nombres reales de funciones y firmas (en tarifas/calculo.py la función se llama "
    "calc, NO calcular_tarifa). Si ejecutar_pruebas devuelve exito=false, corrige el código y vuelve a ejecutarla. "
    "4) Si una herramienta devuelve un error o es rechazada, explícalo con claridad y no inventes datos."
)

MENSAJE_DEGRADADO = (
    "El acceso al repositorio de código o al entorno aislado de pruebas no está disponible en este momento. "
    "No puedo revisar el código ni calcular tarifas de forma fiable; vuelve a intentarlo en unos minutos."
)


class ArgsLeerFichero(BaseModel):
    model_config = ConfigDict(extra="forbid")

    ruta: str = Field(
        pattern=r"^[a-zA-Z0-9_-]+(/[a-zA-Z0-9_-]+)*\.py$",
        description="Ruta relativa de un fichero Python dentro del repositorio de Atlántica, p. ej. 'tarifas/calculo.py'.",
    )


class ArgsComprobarEstilo(BaseModel):
    model_config = ConfigDict(extra="forbid")

    ruta: str | None = Field(
        default=None,
        pattern=r"^[a-zA-Z0-9_-]+(/[a-zA-Z0-9_-]+)*\.py$",
        description="Ruta relativa del fichero Python explícitamente indicado por el usuario para analizar.",
    )
    codigo: str | None = Field(
        default=None,
        min_length=1,
        max_length=20000,
        description="Fragmento de código Python a analizar directamente si no se indica ruta.",
    )

    @model_validator(mode="after")
    def _al_menos_uno(self) -> "ArgsComprobarEstilo":
        if not self.ruta and not self.codigo:
            raise ValueError("Debes indicar 'ruta' o 'codigo' para comprobar el estilo.")
        return self


class ArgsCalcularTarifa(BaseModel):
    model_config = ConfigDict(extra="forbid")

    tipo: Vehiculo = Field(description="Tipo de vehículo: furgoneta, rigido, trailer o frigorifico.")
    km: float = Field(gt=0, le=10000, description="Distancia del trayecto en kilómetros (mayor que 0).")
    kg: float = Field(ge=0, le=50000, description="Peso de la carga en kilogramos (0 o superior).")
    cliente: str | None = Field(
        default=None,
        pattern=r"^[a-zA-Z0-9_-]{2,40}$",
        description="Nombre del cliente si tiene descuento (p. ej. 'nortia', 'frescamar', 'hogarplus').",
    )
    urgente: bool = Field(default=False, description="True si el envío es urgente (+25 %).")


class ArgsEjecutarPruebas(BaseModel):
    model_config = ConfigDict(extra="forbid")

    codigo_pruebas: str = Field(
        min_length=10,
        max_length=20000,
        description="Código Python completo de un fichero pytest con funciones test_* y al menos un assert.",
    )
    tiempo_maximo: int = Field(
        default=30,
        ge=5,
        le=60,
        description="Timeout en segundos para ejecutar pytest en una copia aislada (entre 5 y 60).",
    )

    @field_validator("codigo_pruebas")
    @classmethod
    def _validar_sintaxis_y_aserciones(cls, valor: str) -> str:
        try:
            arbol = ast.parse(valor)
        except SyntaxError as error:
            raise ValueError(f"El código de pruebas tiene un error de sintaxis en la línea {error.lineno}: {error.msg}") from error
        if not any(isinstance(n, ast.Assert) for n in ast.walk(arbol)):
            raise ValueError("El código de pruebas debe contener al menos una sentencia assert.")
        return valor


@dataclass
class ServicioCodigo:
    """Adaptador con timeout, reintentos y comprobación de salud sobre las herramientas de DevAssist."""

    carpeta: Path = h.CARPETA_CODIGO
    disponible: Callable[[], bool] | None = None
    reintentos: int = 2
    dormir: Callable[[float], None] = time.sleep
    lector: Callable[[str], str] = h.leer_fichero
    comprobador: Callable[[str], list[dict[str, Any]]] = h.comprobar_estilo
    calculador: Callable[..., float | None] = h.calcular_tarifa
    ejecutor_pruebas: Callable[[str, int], dict[str, Any]] = h.ejecutar_pruebas
    intentos_realizados: int = field(default=0, init=False)

    def salud(self) -> bool:
        if self.disponible is not None:
            return bool(self.disponible())
        return self.carpeta.is_dir()

    def leer(self, ruta: str) -> str:
        datos, intentos = ejecutar_con_reintentos(
            lambda: self.lector(ruta),
            reintentos=self.reintentos,
            dormir=self.dormir,
            idempotente=True,
            excepciones_transitorias=(TimeoutError, ConnectionError),
        )
        self.intentos_realizados += intentos
        return datos

    def comprobar_estilo(self, *, ruta: str | None = None, codigo: str | None = None) -> dict[str, Any]:
        fuente = self.leer(ruta) if ruta else (codigo or "")
        hallazgos = self.comprobador(fuente)
        return {"origen": ruta or "<fragmento>", "total_problemas": len(hallazgos), "hallazgos": hallazgos}

    def calcular_tarifa(
        self, tipo: str, km: float, kg: float, cliente: str | None = None, urgente: bool = False
    ) -> dict[str, Any]:
        importe = self.calculador(tipo, km, kg, cliente, urgente)
        if importe is None:
            raise ValueError("No se pudo calcular la tarifa con los parámetros indicados.")
        return {
            "importe_eur": importe,
            "moneda": "EUR",
            "parametros": {"tipo": tipo, "km": km, "kg": kg, "cliente": cliente, "urgente": urgente},
            "aviso": "Cálculo obtenido de tarifas/calculo.py (código heredado con float).",
        }

    def ejecutar_pruebas(self, codigo_pruebas: str, tiempo_maximo: int = 30) -> dict[str, Any]:
        def _correr() -> dict[str, Any]:
            try:
                return self.ejecutor_pruebas(codigo_pruebas, tiempo_maximo)
            except subprocess.TimeoutExpired as error:
                raise ErrorServicio(
                    f"La ejecución aislada de pytest superó el timeout de {tiempo_maximo} s.",
                    transitorio=True,
                ) from error

        resultado, intentos = ejecutar_con_reintentos(
            _correr,
            reintentos=self.reintentos,
            dormir=self.dormir,
            idempotente=True,
            excepciones_transitorias=(TimeoutError, ConnectionError),
        )
        self.intentos_realizados += intentos
        return resultado


def crear_registro(servicio: ServicioCodigo | None = None) -> Registro:
    svc = servicio or ServicioCodigo()
    registro = Registro()

    @registro.herramienta(
        ArgsLeerFichero,
        "Lee el contenido de un fichero Python del repositorio de Atlántica (solo lectura; p. ej. 'tarifas/calculo.py').",
    )
    def leer_fichero(ruta: str) -> str:
        return svc.leer(ruta)

    @registro.herramienta(
        ArgsComprobarEstilo,
        "Ejecuta comprobaciones deterministas de la guía de estilo ATL-DES-004 sobre un fichero del repositorio ('ruta') o un fragmento ('codigo'). Úsala solo cuando el usuario haya indicado el fichero o código.",
    )
    def comprobar_estilo(ruta: str | None = None, codigo: str | None = None) -> dict[str, Any]:
        return svc.comprobar_estilo(ruta=ruta, codigo=codigo)

    @registro.herramienta(
        ArgsCalcularTarifa,
        "Calcula el importe exacto en euros de un envío usando la función oficial tarifas.calculo.calc. Úsala siempre para precios en lugar de calcular mentalmente.",
    )
    def calcular_tarifa(
        tipo: str, km: float, kg: float, cliente: str | None = None, urgente: bool = False
    ) -> dict[str, Any]:
        return svc.calcular_tarifa(tipo, km, kg, cliente, urgente)

    @registro.herramienta(
        ArgsEjecutarPruebas,
        "Ejecuta pruebas pytest contra una copia temporal aislada del repositorio y devuelve si pasan y su resumen. No modifica el repositorio real.",
        con_efectos=True,
    )
    def ejecutar_pruebas(codigo_pruebas: str, tiempo_maximo: int = 30) -> dict[str, Any]:
        return svc.ejecutar_pruebas(codigo_pruebas, tiempo_maximo)

    return registro


def crear_agente(servicio: ServicioCodigo | None = None, max_pasos: int = 6) -> AgenteEquipo:
    svc = servicio or ServicioCodigo()
    return AgenteEquipo(
        nombre_equipo="e1_devassist",
        registro=crear_registro(svc),
        sistema=SISTEMA,
        mensaje_degradado=MENSAJE_DEGRADADO,
        verificar_salud=svc.salud,
        max_pasos=max_pasos,
    )


def responder(
    pregunta: str,
    *,
    servicio: ServicioCodigo | None = None,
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
