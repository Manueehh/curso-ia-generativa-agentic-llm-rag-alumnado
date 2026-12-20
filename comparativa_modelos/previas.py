"""Mediciones previas para las prácticas 2 y 3: cinco preguntas con los tres modelos del curso y memoria por contexto."""
import json
import subprocess
import equipos_datos as ed
from motor import OLLAMA, RESULTADOS, Modelo, pedir

PREG = {"e1_devassist": ["¿Puedo usar float para importes en Python? ¿Qué uso?", "Escribe una función Python con tipos y docstring que sume el IVA del 21 % usando Decimal.", "¿Qué diferencia hay entre logging y print en producción?", "Escribe una prueba pytest para una función que devuelve None si km es 0.", "¿Para qué sirve mypy en modo estricto?"],
        "e2_infrapilot": ["¿Para qué sirven las etiquetas de un recurso en la nube?", "Escribe un bloque Terraform para un bucket S3 privado.", "¿Qué es una base de datos Multi-AZ?", "¿Por qué no se abre el puerto 22 a Internet?", "Suma estos costes mensuales: 35, 36, 36 y 70 euros."],
        "e3_pmo_copilot": ["Escribe una historia de usuario para recibir un aviso 30 minutos antes de una entrega.", "Si un riesgo tiene probabilidad 4 e impacto 4, ¿cuál es su exposición?", "¿Qué diferencia hay entre definición de preparado y definición de hecho?", "Resume en una frase: «El sprint 22 cerró con 30 de 34 puntos y FARO-142 pasa al 23».", "Da dos criterios Gherkin para iniciar sesión."]}
CLAVES = ["granite4-micro", "gemma3-4b", "qwen3-4b"]
medidas = {e: {} for e in PREG}
memoria = []
for clave in CLAVES:
    m = Modelo(clave)
    m.pedir("hola", "previas", max_tokens=2)
    for equipo, ps in PREG.items():
        filas = []
        for p in ps:
            r = m.mensaje([{"role": "user", "content": p}], "previas", max_tokens=500)
            filas.append(dict(pregunta=p, respuesta=r["texto"][:700], segundos=round(r["s"], 2), tokens=r["salida"]))
        medidas[equipo][m.id] = dict(tiempo_medio_s=round(sum(f["segundos"] for f in filas) / 5, 2), tokens_s=round(sum(f["tokens"] for f in filas) / sum(f["segundos"] for f in filas), 1),
                                     admite_herramientas=clave != "gemma3-4b", respuestas=filas)
    for ctx in (4096, 8192, 16384):
        pedir(OLLAMA + "/api/generate", dict(model=m.id, prompt="hola", stream=False, options=dict(num_ctx=ctx, num_predict=1)))
        x = next(x for x in pedir(OLLAMA + "/api/ps")["models"] if x["name"] == m.id)
        memoria.append(dict(modelo=m.id, num_ctx=ctx, memoria_total_gb=round(x["size"] / 1e9, 2), en_gpu_gb=round(x["size_vram"] / 1e9, 2)))
    subprocess.run(["ollama", "stop", m.id])
(RESULTADOS / "medidas_p2.json").write_text(json.dumps(medidas, ensure_ascii=False, indent=1), encoding="utf8")
(RESULTADOS / "memoria.json").write_text(json.dumps(memoria, indent=1), encoding="utf8")
print(json.dumps(memoria)); print({e: {k: v["tokens_s"] for k, v in d.items()} for e, d in medidas.items()})
