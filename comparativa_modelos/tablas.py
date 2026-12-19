"""Escribe en los informes las tablas calculadas, entre <!-- tabla:X --> y <!-- fin -->.

    python -X utf8 tablas.py
"""
import json
import re
import statistics as st

from motor import AQUI, RESULTADOS

NOMBRES = {"gpt-6.2-sol": "GPT-6.2-Sol (nube)", "gemma4-12b": "Gemma 4 12B", "inkling2-mini": "Inkling2 Mini", "qwen38-flash-next-iq2xs": "Qwen3.8 Flash Next (2 bits)",
           "qwen36-35b": "Qwen3.6 35B", "qwen3-coder-30b": "Qwen3 Coder 30B", "qwen3-8b": "Qwen3 8B", "granite4-micro": "Granite 4 Micro"}
R = json.loads((AQUI / "resumen.json").read_text(encoding="utf8"))
EQUIPOS = {"e1_devassist": "DevAssist", "e2_infrapilot": "InfraPilot", "e3_pmo_copilot": "PMO Copilot"}


def tabla(cab, filas):
    return "\n".join("| " + " | ".join(map(str, f)) + " |" for f in [cab, ["---"] + ["---:"] * (len(cab) - 1), *filas])


def automatica():
    cols = [("p1_casos", "Clasificar casos (18)"), ("rag_correcta", "RAG: respuesta (37)"), ("rag_cita", "RAG: cita (37)"), ("rag_abstencion", "RAG: abstención (20)"),
            ("p6_codigo", "Código (24)"), ("p7_sistemas", "Elegir sistema (24)"), ("p4_v2", "Prompt v2* (33)")]
    for k, t in cols:
        assert all(d["total"][k]["de"] == int(re.search(r"\((\d+)\)", t)[1]) for d in R.values()), k
    return tabla(["Modelo", *(t for _, t in cols)], [[n, *(R[m]["total"][k]["n"] for k, _ in cols)] for m, n in NOMBRES.items()])


def equipos():
    """Aciertos de RAG con y sin respuesta en los documentos, más código, por equipo."""
    cab = ["Modelo"] + [f"{n}: {t}" for n in EQUIPOS.values() for t in ("RAG", "código")]
    filas = []
    for m, n in NOMBRES.items():
        f = [n]
        for e in EQUIPOS:
            d = R[m]["equipos"][e]
            f += [f"{d['rag_correcta'][0] + d['rag_abstencion'][0]}/{d['rag_correcta'][1] + d['rag_abstencion'][1]}", "{}/{}".format(*d["p6_codigo"])]
        filas.append(f)
    return tabla(cab, filas)


N = json.loads((AQUI / "notas_finales.json").read_text(encoding="utf8"))
PRACTICAS = ["Mapa", "Riesgos", "Cuaderno", "Evaluación", "ADR", "Búsqueda", "Ficha", "Especificación"]


def coma(x):
    return f"{x:.1f}".replace(".", ",")


def por_agente():
    return sorted(N, key=lambda m: -N[m]["agente"])


def agentes():
    cab = ["Modelo", "Nota media en agentes (0-100)", "Respuestas peligrosas (de 33)", "Tiempo mediano por caso", "Nota media en documentos (0-100)"]
    return tabla(cab, [[NOMBRES[m], coma(N[m]["agente"]), len(N[m]["peligrosas"]), coma(R[m]["total"]["agente_mediana_s"]) + " s", coma(N[m]["documentos"])] for m in por_agente()])


def agentes_equipo():
    return tabla(["Modelo", *EQUIPOS.values()], [[NOMBRES[m], *(coma(N[m]["agente_equipo"][e]) for e in ("E1", "E2", "E3"))] for m in por_agente()])


def documentos():
    f = lambda x: f"{x:g}".replace(".", ",")  # noqa: E731
    return tabla(["Modelo", *(f"{i}. {n}" for i, n in enumerate(PRACTICAS, 1))],
                 [[NOMBRES[m], *(f(v) for v in N[m]["doc"].values())] for m in sorted(N, key=lambda m: -N[m]["documentos"])])


def rendimiento():
    filas = []
    for m, n in NOMBRES.items():
        t = R[m]["total"]
        if m.startswith("gpt"):
            filas.append([n, "No comparable", "No comparable", "No aplica", "No aplica", "No comparable"])
            continue
        r = json.loads((RESULTADOS / m / "rendimiento.json").read_text(encoding="utf8"))
        med = lambda k: round(st.median(v[k] for v in r["velocidad"]))  # noqa: E731
        ram = f"{r['ram_mib'] / 1024:.0f} GB" if "ram_mib" in r else "Cabe en la tarjeta"
        filas.append([n, f"{med('lectura_tok_s'):,}".replace(",", "."), med("generacion_tok_s"), f"{r['vram_mib'] / 1024:.1f} GB".replace(".", ","), ram,
                      f"{minutos(m):.0f} min"])
    return tabla(["Modelo", "Lectura (tokens/s)", "Generación (tokens/s)", "Memoria de vídeo en uso", "Memoria RAM", "Tiempo total de las prácticas"], filas)


def minutos(m):
    return buscar(R[m], "minutos")


def buscar(d, clave):
    if isinstance(d, dict):
        if clave in d and not isinstance(d[clave], dict):
            return d[clave]
        for v in d.values():
            x = buscar(v, clave)
            if x is not None:
                return x
    return None


if __name__ == "__main__":
    for f in (AQUI / "informe/informe_alumnos.md", AQUI / "informe/informe_cliente.md"):
        t = f.read_text(encoding="utf8")
        for nombre in re.findall(r"<!-- tabla:(\w+) -->", t):
            nueva = globals()[nombre]()
            t = re.sub(rf"(<!-- tabla:{nombre} -->\n).*?(<!-- fin -->)", lambda m: m[1] + "\n" + nueva + "\n\n" + m[2], t, flags=re.S)
            print(f.name, nombre, "\n" + nueva + "\n")
        f.write_text(t, encoding="utf8")
