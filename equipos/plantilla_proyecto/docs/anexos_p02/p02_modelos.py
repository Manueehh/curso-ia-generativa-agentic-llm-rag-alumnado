"""Práctica 2.2: compara modelos con cinco preguntas del reto R3 (PMO Copilot).

Uso (desde la raíz del repositorio):
    python equipos/plantilla_proyecto/docs/anexos_p02/p02_modelos.py salida.json granite4:micro gemma3:4b qwen3:4b
Para LM Studio: LLM_BASE_URL=http://localhost:1234/v1 ... granite-4.0-micro
Usa comparar_modelos del ejercicio 3. Cada pregunta se repite 2 veces para medir el tiempo;
se guarda la primera respuesta y la media de las métricas. Antes de cada modelo se hace una
llamada de calentamiento para no contar el tiempo de carga.

Criterio de calidad (fijado antes de mirar las respuestas):
5 correcta, completa, en el formato pedido y sin datos inventados · 4 correcta con un fallo menor
3 se aparta claramente del formato pedido · 2 error importante (dato o cálculo) · 1 inútil
"""
import json
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[4]  # raíz del repositorio del curso
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(RAIZ / "sesion_02_ia_responsable_genai" / "ejercicios"))
from comun import llm  # noqa: E402
from s02_ej3_comparar_modelos import comparar_modelos  # noqa: E402

ACTA = (RAIZ / "datos/atlantica/proyectos/actas/2026-11-24_seguimiento_faro2.md").read_text()

PREGUNTAS = {
    "P1 acciones": f"Extrae las acciones de esta acta como una lista JSON de objetos con las claves "
                   f"accion, responsable y fecha (dd/mm). Devuelve solo el JSON.\n\n{ACTA}",
    "P2 historia": "Redacta una historia de usuario para el portal Faro 2.0: avisar por correo a la tienda "
                   "30 minutos antes de que llegue el camión. Formato obligatorio del título: «Como <rol> quiero "
                   "<objetivo> para <beneficio>», y dos criterios de aceptación en Gherkin "
                   "(«Dado…, cuando…, entonces…»). Añade una estimación en puntos de la serie 1, 2, 3, 5, 8, 13.",
    "P3 semaforo": "En Atlántica el semáforo de plazo es verde si la desviación es igual o inferior al 5 %, "
                   "ámbar entre el 5 % y el 15 % y rojo si supera el 15 %. Un sprint comprometió 34 puntos y "
                   "completó 30. ¿Qué porcentaje de desviación hay y qué color corresponde? Responde en una línea.",
    "P4 riesgo": "Un riesgo tiene probabilidad 5 e impacto 3. En Atlántica la exposición es probabilidad × impacto "
                 "y los riesgos con exposición igual o superior a 15 se escalan al comité de dirección. "
                 "¿Cuál es la exposición y hay que escalarlo? Responde en una línea.",
    "P5 resumen": f"Resume esta acta en tres líneas para el informe semanal a dirección.\n\n{ACTA}",
}

HERRAMIENTA = [{
    "type": "function",
    "function": {
        "name": "crear_historia",
        "description": "Crea una historia de usuario en el backlog de Faro",
        "parameters": {"type": "object", "properties": {
            "titulo": {"type": "string"}, "puntos": {"type": "integer"}, "responsable": {"type": "string"}},
            "required": ["titulo", "puntos", "responsable"]},
    },
}]


def prueba_herramientas(modelo: str) -> str:
    try:
        r = llm.chat_completo("Crea en el backlog la historia «Como tienda quiero exportar mis envíos a CSV "
                              "para analizarlos», de 3 puntos, para Iván Seoane.",
                              modelo=modelo, temperatura=0, herramientas=HERRAMIENTA)
        llamadas = r.choices[0].message.tool_calls or []
        return f"sí: {llamadas[0].function.name}({llamadas[0].function.arguments})" if llamadas else "no llamó"
    except Exception as e:  # el modelo no admite herramientas
        return f"error: {str(e)[:150]}"


def main() -> None:
    salida, modelos = Path(sys.argv[1]), sys.argv[2:]
    datos = json.loads(salida.read_text()) if salida.exists() else {"preguntas": {}, "herramientas": {}}
    for modelo in modelos:
        llm.chat("Hola", modelo=modelo, temperatura=0)  # calentamiento
        for clave, pregunta in PREGUNTAS.items():
            r1 = comparar_modelos(pregunta, [modelo])[0]
            r2 = comparar_modelos(pregunta, [modelo])[0]
            datos["preguntas"].setdefault(clave, []).append({
                "modelo": modelo, "respuesta": r1["respuesta"],
                "segundos": round((r1["segundos"] + r2["segundos"]) / 2, 1),
                "tokens_salida": round((r1["tokens_salida"] + r2["tokens_salida"]) / 2),
                "tokens_por_segundo": round((r1["tokens_por_segundo"] + r2["tokens_por_segundo"]) / 2, 1),
            })
            print(modelo, clave, datos["preguntas"][clave][-1]["segundos"], flush=True)
            salida.write_text(json.dumps(datos, ensure_ascii=False, indent=2))  # guarda tras cada pregunta
        datos["herramientas"][modelo] = prueba_herramientas(modelo)
        salida.write_text(json.dumps(datos, ensure_ascii=False, indent=2))
        if ":" in modelo:
            subprocess.run(["ollama", "stop", modelo], check=False)


if __name__ == "__main__":
    main()
