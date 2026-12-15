"""Sesión 3 - Ejercicio 4: muestreo y benchmark local frente a servidor.

    python sesion_03_llm_tokens_contexto/ejercicios/s03_ej4_muestreo_benchmark.py

Las funciones parten de la solución publicada por el docente. Resultados de la ejecución del 15/12/2026:

Diversidad (5 respuestas por temperatura, «Propón un nombre para un asistente logístico»), granite4:micro en CPU:

    temperatura 0.0 → 0.4    0.7 → 0.6    1.5 → 0.8

- Más temperatura, más respuestas distintas, como se esperaba.
- Con temperatura 0 no sale 0.2 (una respuesta repetida 5 veces), sino 0.4: dos nombres distintos. Ollama
  en CPU no es del todo determinista ni con temperatura 0, porque el orden de los cálculos en paralelo
  cambia un poco los números. Lo mismo se vio en la práctica 7, donde la misma pregunta unas veces se
  abstenía y otras se inventaba una cifra. Para medir calidad hay que repetir, no fiarse de una ejecución.

Velocidad de generación (tokens/s, 3 repeticiones tras una de calentamiento, 200 tokens máximo):

    Local    granite4:micro (CPU del portátil)          media 4.1   (3.8 – 4.4)
    Servidor qwen3:8b (servidor del curso, Tailscale)   media 62.0  (61.7 – 62.2)

- El servidor genera unas 15 veces más rápido con un modelo casi 3 veces mayor (8B frente a ~3B):
  la diferencia es la GPU, no el modelo.
- La variación entre repeticiones es pequeña en los dos casos, así que la media es representativa.
- Este benchmark mide solo la generación. En un agente cuentan también las varias llamadas por pregunta
  y la carga del servidor compartido: con el asistente del equipo, qwen3:8b tardó 100–130 s por respuesta.
"""

from __future__ import annotations

import os
import statistics
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from comun import llm  # noqa: E402


def generar_varias(prompt: str, temperatura: float, n: int) -> list[str]:
    """Genera ``n`` respuestas al mismo prompt con la temperatura indicada (máximo 30 tokens cada una)."""
    return [llm.chat(prompt, temperatura=temperatura, max_tokens=30) for _ in range(n)]


def diversidad(respuestas: list[str]) -> float:
    """Proporción de respuestas distintas (sin distinguir mayúsculas ni espacios de los extremos).
    Con 2 decimales; 0.0 si la lista está vacía."""
    if not respuestas:
        return 0.0
    return round(len({r.strip().lower() for r in respuestas}) / len(respuestas), 2)


def experimento_temperatura(prompt: str, temperaturas: list[float], n: int = 5) -> dict[float, float]:
    """Diversidad para cada temperatura."""
    return {t: diversidad(generar_varias(prompt, t, n)) for t in temperaturas}


def resumen(muestras: list[float]) -> dict[str, float]:
    """``{"media", "minimo", "maximo"}`` de una lista de velocidades, con 1 decimal. Lista vacía: todo 0.0."""
    if not muestras:
        return {"media": 0.0, "minimo": 0.0, "maximo": 0.0}
    return {"media": round(statistics.mean(muestras), 1), "minimo": round(min(muestras), 1), "maximo": round(max(muestras), 1)}


def benchmark(url: str, clave: str, modelo: str, prompt: str, repeticiones: int = 3) -> dict[str, float]:
    """Tokens por segundo de un servidor compatible con OpenAI. La primera llamada (calentamiento) no cuenta."""
    from openai import OpenAI

    cliente = OpenAI(base_url=url, api_key=clave, timeout=300)
    muestras = []
    for i in range(repeticiones + 1):
        inicio = time.perf_counter()
        r = cliente.chat.completions.create(model=modelo, messages=[{"role": "user", "content": prompt}],
                                            max_tokens=200, temperature=0)
        segundos = time.perf_counter() - inicio
        if i > 0 and r.usage and segundos:
            muestras.append(r.usage.completion_tokens / segundos)
    return resumen(muestras)


if __name__ == "__main__":
    print(experimento_temperatura("Propón un nombre para un asistente logístico. Solo el nombre.", [0.0, 0.7, 1.5]))
    prompt = "Explica en 150 palabras qué es la gestión de almacenes."
    print("Local:", benchmark(llm.URL_BASE, llm.CLAVE_API, llm.MODELO_CHAT, prompt))
    servidor = os.getenv("SERVIDOR_CURSO_URL")
    if servidor:
        print("Servidor:", benchmark(servidor, os.getenv("SERVIDOR_CURSO_CLAVE", "ollama"),
                                     os.getenv("SERVIDOR_CURSO_MODELO", "qwen3:14b"), prompt))
    else:
        print("Define SERVIDOR_CURSO_URL (y SERVIDOR_CURSO_CLAVE, SERVIDOR_CURSO_MODELO) en .env para medir el servidor.")
