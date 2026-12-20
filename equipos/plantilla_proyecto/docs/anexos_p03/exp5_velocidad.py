"""Experimento 5 del cuaderno (práctica 3): velocidad de generación en el portátil y en el servidor del curso.

Mismo método que la medición local del cuaderno: 4 llamadas de hasta 200 tokens con temperatura 0; la
primera es de calentamiento y no cuenta. Se mide el mismo modelo (granite4:micro) en los dos sitios para
separar el efecto del hardware del efecto del modelo, y dos modelos mayores en el servidor.

    python docs/anexos_p03/exp5_velocidad.py      (con Tailscale conectado a la red del curso)

El prompt es genérico: no se envían actas ni datos del backlog. Resultados en exp5_velocidad.json.
"""
import os
import json, time
from openai import OpenAI
PROMPT = "Resume en unas 150 palabras qué debe contener el informe de estado semanal de un proyecto de software."
CASOS = [("Portátil de Manuel (CPU)", "http://localhost:11434/v1", "granite4:micro"),
         ("Servidor del curso", "http://100.126.85.25:11434/v1", "granite4:micro"),
         ("Servidor del curso", "http://100.126.85.25:11434/v1", "qwen3:8b"),
         ("Servidor del curso", "http://100.126.85.25:11434/v1", "gemma4:12b")]
salida = []
for donde, url, modelo in CASOS:
    c = OpenAI(base_url=url, api_key=os.getenv("LLM_API_KEY", "ollama"), timeout=600)
    filas = []
    for i in range(4):
        t = time.perf_counter()
        r = c.chat.completions.create(model=modelo, messages=[{"role": "user", "content": PROMPT}], max_tokens=200, temperature=0)
        s = time.perf_counter() - t
        filas.append({"llamada": "calentamiento" if i == 0 else i, "tokens": r.usage.completion_tokens, "segundos": round(s, 2),
                      "tokens_s": round(r.usage.completion_tokens / s, 1)})
    media = round(sum(f["tokens_s"] for f in filas[1:]) / 3, 1)
    salida.append({"donde": donde, "modelo": modelo, "filas": filas, "media": media})
    print(donde, modelo, filas, "media", media, flush=True)
json.dump(salida, open(__file__.replace(".py", ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

