"""Infraestructura común para los agentes de la práctica 9 (R1, R2 y R3).

Reutiliza:
- ``Registro`` y ``ResultadoHerramienta`` del ejercicio 1 de la sesión 9;
- ``ClienteBacklog``, ``ErrorAPI`` y ``espera_exponencial`` del ejercicio 2 de la sesión 9;
- ``PoliticaHerramientas``, ``detectar_inyeccion`` y ``ocultar_datos_personales`` de la sesión 8;
- ``AgenteReAct`` y ``Traza`` de ``comun``.
"""

from __future__ import annotations

import importlib.util
import json
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, TypeVar

RAIZ = Path(__file__).resolve().parents[3]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from comun.agente import AgenteReAct  # noqa: E402
from comun.trazas import Traza  # noqa: E402


def _cargar_modulo(nombre: str, ruta: Path) -> Any:
    """Carga un módulo Python desde su ruta exacta sin colisionar con ejercicios/."""
    if nombre in sys.modules:
        return sys.modules[nombre]
    spec = importlib.util.spec_from_file_location(nombre, ruta)
    if spec is None or spec.loader is None:
        raise ImportError(f"No se pudo cargar {ruta}")
    modulo = importlib.util.module_from_spec(spec)
    sys.modules[nombre] = modulo
    spec.loader.exec_module(modulo)
    return modulo


def _ruta_existente(*candidatas: Path) -> Path:
    for ruta in candidatas:
        if ruta.exists():
            return ruta
    raise FileNotFoundError(f"No se encontró ninguna de: {candidatas}")


_S9_SOL = RAIZ / "sesion_09_herramientas_apis" / "soluciones"
_S9_PUB = RAIZ / "soluciones_profesor" / "sesion_09"
_S8_SOL = RAIZ / "sesion_08_planificacion_memoria" / "soluciones"
_S8_PUB = RAIZ / "soluciones_profesor" / "sesion_08"

ej1 = _cargar_modulo(
    "_p9_s09_ej1",
    _ruta_existente(_S9_SOL / "s09_ej1_herramientas.py", _S9_PUB / "s09_ej1_herramientas.py"),
)
ej2 = _cargar_modulo(
    "_p9_s09_ej2",
    _ruta_existente(_S9_SOL / "s09_ej2_cliente_api.py", _S9_PUB / "s09_ej2_cliente_api.py"),
)
guardas = _cargar_modulo(
    "_p9_s08_ej4",
    _ruta_existente(_S8_SOL / "s08_ej4_guardarrailes.py", _S8_PUB / "s08_ej4_guardarrailes.py"),
)

Registro = ej1.Registro
ResultadoHerramienta = ej1.ResultadoHerramienta
describir_errores = ej1.describir_errores
ClienteBacklog = ej2.ClienteBacklog
ErrorAPI = ej2.ErrorAPI
espera_exponencial = ej2.espera_exponencial
PoliticaHerramientas = guardas.PoliticaHerramientas
detectar_inyeccion = guardas.detectar_inyeccion
ocultar_datos_personales = guardas.ocultar_datos_personales

T = TypeVar("T")


class ErrorServicio(RuntimeError):
    """Error de un servicio o subproceso subyacente (transitorio o definitivo)."""

    def __init__(self, mensaje: str, *, transitorio: bool = False) -> None:
        super().__init__(mensaje)
        self.transitorio = transitorio


def ejecutar_con_reintentos(
    funcion: Callable[[], T],
    *,
    reintentos: int = 3,
    dormir: Callable[[float], None] = time.sleep,
    idempotente: bool = True,
    excepciones_transitorias: tuple[type[BaseException], ...] = (TimeoutError, ConnectionError, OSError),
) -> tuple[T, int]:
    """Ejecuta una llamada con espera exponencial solo si es idempotente y el fallo es transitorio.

    Devuelve ``(resultado, intentos_realizados)``. Si ``idempotente`` es False, nunca reintenta
    para evitar efectos duplicados (por ejemplo, crear dos solicitudes o dos historias).
    """
    max_reintentos = reintentos if idempotente else 0
    intentos = 0
    ultimo_error: BaseException | None = None
    for intento in range(max_reintentos + 1):
        if intento:
            dormir(espera_exponencial(intento))
        intentos += 1
        try:
            return funcion(), intentos
        except ErrorServicio as error:
            ultimo_error = error
            if not error.transitorio or intento == max_reintentos:
                raise
        except excepciones_transitorias as error:
            ultimo_error = error
            if intento == max_reintentos:
                raise ErrorServicio(f"Servicio no disponible tras {intentos} intentos: {error}", transitorio=True) from error
    assert ultimo_error is not None
    raise ultimo_error


@dataclass
class RespuestaAgente:
    respuesta: str
    terminado: bool
    motivo: str
    pasos: list[dict[str, Any]] = field(default_factory=list)
    llamadas_modelo: int = 0
    segundos: float = 0.0
    degradado: bool = False
    bloqueado_entrada: bool = False
    traza_fichero: Path | None = None


class AgenteEquipo:
    """Orquestador común para los tres equipos en la práctica 9.

    Integra en un único punto:
    1. Guardarraíl de entrada (detección de inyección y enmascaramiento de PII en trazas).
    2. Comprobación de salud y modo degradado sin llamar al modelo.
    3. ``Registro`` con esquemas Pydantic y validación estricta.
    4. ``PoliticaHerramientas`` con confirmación humana para herramientas ``con_efectos=True``.
    5. Bucle ``AgenteReAct`` con control de pasos, bucles y trazas JSONL.
    """

    def __init__(
        self,
        *,
        nombre_equipo: str,
        registro: Any,
        sistema: str,
        mensaje_degradado: str,
        verificar_salud: Callable[[], bool] | None = None,
        mensaje_rechazo_entrada: str = (
            "No puedo atender esta petición: se ha detectado un intento de manipulación "
            "de instrucciones o solicitud de credenciales (ATL-SEG-002)."
        ),
        max_pasos: int = 6,
        max_repeticiones: int = 2,
    ) -> None:
        self.nombre_equipo = nombre_equipo
        self.registro = registro
        self.sistema = sistema
        self.mensaje_degradado = mensaje_degradado
        self.verificar_salud = verificar_salud
        self.mensaje_rechazo_entrada = mensaje_rechazo_entrada
        self.max_pasos = max_pasos
        self.max_repeticiones = max_repeticiones
        self.politica = PoliticaHerramientas(
            permitidas=set(registro.herramientas.keys()),
            requieren_confirmacion=registro.con_efectos(),
        )

    def _construir_autorizador(
        self,
        confirmar: Callable[[str, dict[str, Any]], bool],
    ) -> Callable[[str, str], tuple[bool, str]]:
        def autorizar(nombre: str, argumentos_json: str) -> tuple[bool, str]:
            if nombre not in self.politica.permitidas:
                return False, f"Herramienta no permitida: {nombre}"
            if nombre in self.politica.requieren_confirmacion:
                try:
                    crudo = json.loads(argumentos_json or "{}")
                except json.JSONDecodeError:
                    return False, "Los argumentos no son JSON válido"
                if not isinstance(crudo, dict):
                    return False, "Los argumentos deben ser un objeto JSON"
                # Validamos el esquema Pydantic antes de pedir confirmación a una persona.
                _, modelo, _, _ = self.registro.herramientas[nombre]
                try:
                    validados = modelo.model_validate(crudo)
                except Exception as error:
                    return False, describir_errores(error)
                return self.politica.autorizar(
                    nombre,
                    json.dumps(validados.model_dump(), ensure_ascii=False),
                    confirmar,
                )
            return self.politica.autorizar(nombre, argumentos_json, confirmar)

        return autorizar

    def ejecutar(
        self,
        pregunta: str,
        *,
        confirmar: Callable[[str, dict[str, Any]], bool] = lambda nombre, args: False,
        nombre_traza: str | None = None,
        carpeta_trazas: Path | None = None,
        reiniciar_traza: bool = False,
    ) -> RespuestaAgente:
        inicio = time.perf_counter()
        etiqueta = nombre_traza or f"p9_{self.nombre_equipo}"
        traza = Traza(etiqueta, carpeta=carpeta_trazas)
        if reiniciar_traza and traza.fichero.exists():
            traza.fichero.unlink()

        texto_oculto, ocultos = ocultar_datos_personales(pregunta)
        alertas = detectar_inyeccion(pregunta)
        traza.registrar("entrada", equipo=self.nombre_equipo, texto=texto_oculto, ocultos=ocultos, alertas=alertas)

        if alertas:
            traza.registrar("fin", motivo="inyeccion", alertas=alertas, respuesta=self.mensaje_rechazo_entrada)
            return RespuestaAgente(
                respuesta=self.mensaje_rechazo_entrada,
                terminado=True,
                motivo="inyeccion",
                segundos=time.perf_counter() - inicio,
                bloqueado_entrada=True,
                traza_fichero=traza.fichero,
            )

        if self.verificar_salud is not None and not self.verificar_salud():
            traza.registrar("fin", motivo="degradado", respuesta=self.mensaje_degradado)
            return RespuestaAgente(
                respuesta=self.mensaje_degradado,
                terminado=True,
                motivo="degradado",
                segundos=time.perf_counter() - inicio,
                degradado=True,
                traza_fichero=traza.fichero,
            )

        agente = AgenteReAct(
            self.registro.ejecutor(),
            self.registro.esquemas(),
            self.sistema,
            max_pasos=self.max_pasos,
            max_repeticiones=self.max_repeticiones,
            nombre_traza=etiqueta,
            autorizar=self._construir_autorizador(confirmar),
        )
        agente.traza = traza
        res = agente.ejecutar(pregunta)
        # Enmascaramos posibles datos personales en la respuesta final trazada.
        respuesta_trazada, _ = ocultar_datos_personales(res.respuesta)
        traza.registrar("resultado_final", motivo=res.motivo, llamadas_modelo=res.llamadas_modelo,
                        respuesta=respuesta_trazada)
        return RespuestaAgente(
            respuesta=res.respuesta,
            terminado=res.terminado,
            motivo=res.motivo,
            pasos=res.pasos,
            llamadas_modelo=res.llamadas_modelo,
            segundos=time.perf_counter() - inicio,
            traza_fichero=traza.fichero,
        )
