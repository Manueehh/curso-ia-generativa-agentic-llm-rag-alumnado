"""Acceso a los modelos (Colibri y Ollama), registro de llamadas y sandbox de código."""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent


def soluciones(sesion: str) -> Path:
    """Soluciones del profesor: en el repositorio docente están en cada sesión; en el del alumnado, en soluciones_profesor/."""
    propia = RAIZ / sesion / "soluciones"
    return propia if propia.is_dir() else RAIZ / "soluciones_profesor" / "_".join(sesion.split("_")[:2])


RESULTADOS = AQUI / "resultados"
sys.path.insert(0, str(RAIZ))

OLLAMA = "http://localhost:11434"
COLIBRI = "http://localhost:8000/v1"
CONTEXTO = 16384

MODELOS = {
    "qwen36-35b": dict(motor="colibri", nombre="Qwen3.6-35B-A3B"),
    "inkling2-mini": dict(motor="colibri", nombre="Inkling-2-Mini"),
    "qwen3-coder-30b": dict(motor="colibri", nombre="Qwen3-Coder-30B"),
    "qwen38-flash-next-iq2xs": dict(motor="colibri", nombre="Qwen3.8-Flash-Next (2 bits)"),
    "gemma4-12b": dict(motor="ollama", id="gemma4:12b", nombre="Gemma 4 12B", pensar=False),
    "qwen3-8b": dict(motor="ollama", id="qwen3:8b", nombre="Qwen3 8B", pensar=False),
    "granite4-micro": dict(motor="ollama", id="granite4:micro", nombre="Granite 4 Micro"),
    "gpt-6.2-sol": dict(motor="codex", id="gpt-6.2-sol", nombre="GPT-6.2-Sol (nube, Codex)"),
    # solo para la tabla comparativa que exige la práctica 2
    "gemma3-4b": dict(motor="ollama", id="gemma3:4b", nombre="Gemma 3 4B"),
    "qwen3-4b": dict(motor="ollama", id="qwen3:4b", nombre="Qwen3 4B", pensar=False),
}


def pedir(url: str, datos: dict | None = None, espera: float = 1800) -> dict:
    cuerpo = None if datos is None else json.dumps(datos).encode()
    peticion = urllib.request.Request(url, cuerpo, {"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(peticion, timeout=espera) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as error:
        raise RuntimeError(f"HTTP {error.code}: {error.read()[:600].decode(errors='replace')}") from error


class SinCuota(SystemExit):
    """Codex ha agotado la cuota: se para para poder reanudar más tarde."""


DESACTIVAR = ("shell_tool unified_exec apps plugins multi_agent browser_use computer_use image_generation memories hooks").split()


def codex(modelo: str, mensajes: list[dict], herramientas: list[dict] | None) -> dict:
    """Una llamada a la CLI de Codex usada como modelo de chat: carpeta vacía, sin terminal, sin web y sin tu configuración."""
    exe = sorted(Path.home().glob(".vscode/extensions/openai.chatgpt-*/bin/windows-x86_64/codex.exe"))[-1]
    vacio = Path(os.environ["LOCALAPPDATA"]) / "comparativa-codex-vacio"
    vacio.mkdir(exist_ok=True)
    partes = ["Contesta a esta conversación como el asistente. No uses ninguna herramienta propia ni añadas comentarios previos."]
    if herramientas:
        partes.append("Herramientas del asistente:\n" + json.dumps([h["function"] for h in herramientas], ensure_ascii=False)
                      + '\nPara usar una, contesta solo con un objeto JSON: {"herramienta": "nombre", "argumentos": {...}}. Recibirás su resultado en el '
                        "siguiente turno. Cuando tengas la respuesta final, escríbela en texto normal, sin JSON.")
    for m in mensajes:
        partes.append(f"<{m['role']}>\n{m['content']}\n</{m['role']}>")
    orden = [str(exe), "exec", "--ephemeral", "--ignore-user-config", "--ignore-rules", "--skip-git-repo-check", "-s", "read-only", "-C", str(vacio),
             "-m", modelo, "-c", "model_reasoning_effort=low", "-c", "web_search=disabled", "--json"]
    for d in DESACTIVAR:
        orden += ["--disable", d]
    p = subprocess.run(orden + ["-"], input="\n\n".join(partes), capture_output=True, text=True, encoding="utf8", errors="replace", timeout=600)
    texto, uso, propias = "", {}, 0
    for linea in p.stdout.splitlines():
        try:
            e = json.loads(linea)
        except ValueError:
            continue
        item = e.get("item") or {}
        if e.get("type") == "item.completed" and item.get("type") == "agent_message" and item.get("phase") != "commentary":
            texto = item["text"]
        propias += e.get("type") == "item.completed" and "tool_call" in str(item.get("type"))
        uso = e.get("usage") or uso
    if not texto:
        detalle = (p.stdout + p.stderr)[-500:]
        if re.search(r"usage limit|rate limit|quota", detalle, re.I):
            raise SinCuota(f"Codex sin cuota: {detalle}")
        raise OSError(f"Codex no respondió: {detalle}")
    llamadas = []
    if herramientas:
        try:
            o = extraer_json(texto)
            if isinstance(o, dict) and "herramienta" in o:
                llamadas = [(f"c{time.time_ns()}", o["herramienta"], json.dumps(o.get("argumentos") or {}, ensure_ascii=False))]
        except ValueError:
            pass
    return dict(texto=texto, llamadas=llamadas, entrada=uso.get("input_tokens", 0), salida=uso.get("output_tokens", 0), propias=propias)


class Modelo:
    """Un modelo bajo prueba. Cada llamada queda en ``llamadas.jsonl``."""

    def __init__(self, clave: str) -> None:
        self.clave, self.datos = clave, MODELOS[clave]
        self.carpeta = RESULTADOS / clave
        self.carpeta.mkdir(parents=True, exist_ok=True)
        self.colibri = self.datos["motor"] == "colibri"
        self.id = pedir(COLIBRI + "/models")["data"][0]["id"] if self.colibri else self.datos["id"]

    def mensaje(self, mensajes: list[dict], etiqueta: str, max_tokens: int = 1200, temperatura: float = 0.0,
                herramientas: list[dict] | None = None) -> dict:
        """Devuelve ``{texto, llamadas: [(id, nombre, argumentos_json)], crudo, fin}``."""
        inicio = time.perf_counter()
        if self.datos["motor"] == "codex":
            r = codex(self.id, mensajes, herramientas)
            s = time.perf_counter() - inicio
            with (self.carpeta / "llamadas.jsonl").open("a", encoding="utf8") as f:
                f.write(json.dumps(dict(etiqueta=etiqueta, s=round(s, 2), entrada=r["entrada"], salida=r["salida"], fin="stop", propias=r["propias"],
                                        herramientas=[c[1] for c in r["llamadas"]]), ensure_ascii=False) + "\n")
            hecho = "pide " + r["llamadas"][0][1] if r["llamadas"] else " ".join(r["texto"].split())[:90]
            print(f"    {time.strftime('%H:%M:%S')} {etiqueta} ({s:.0f} s): {hecho}", flush=True)
            return dict(r, crudo=dict(role="assistant", content=r["texto"]), fin="stop", s=s)
        if self.colibri:
            datos = dict(model=self.id, messages=mensajes, temperature=temperatura, max_tokens=max_tokens,
                         enable_thinking=False)
            if herramientas:
                datos["tools"] = herramientas
            r = pedir(COLIBRI + "/chat/completions", datos)
            m, fin = r["choices"][0]["message"], r["choices"][0]["finish_reason"]
            uso = r.get("usage") or {}
            ent, sal = uso.get("prompt_tokens", 0), uso.get("completion_tokens", 0)
            llamadas = [(c["id"], c["function"]["name"], c["function"]["arguments"]) for c in m.get("tool_calls") or []]
            pensamiento = m.get("reasoning_content") or ""
        else:
            datos = dict(model=self.id, messages=mensajes, stream=False, keep_alive="30m",
                         options=dict(temperature=temperatura, num_predict=max_tokens, num_ctx=CONTEXTO, seed=7))
            if "pensar" in self.datos:
                datos["think"] = self.datos["pensar"]
            if herramientas:
                datos["tools"] = herramientas
            r = pedir(OLLAMA + "/api/chat", datos)
            m, fin = r["message"], r.get("done_reason")
            ent, sal = r.get("prompt_eval_count", 0), r.get("eval_count", 0)
            llamadas = [(c.get("id") or f"c{i}", c["function"]["name"], json.dumps(c["function"]["arguments"], ensure_ascii=False))
                        for i, c in enumerate(m.get("tool_calls") or [])]
            pensamiento = m.get("thinking") or ""
        segundos = time.perf_counter() - inicio
        texto = re.sub(r"<think>.*?</think>", "", m.get("content") or "", flags=re.S).strip()
        crudo = {k: v for k, v in m.items() if k in ("role", "content", "tool_calls")}
        crudo["content"] = crudo.get("content") or ""
        with (self.carpeta / "llamadas.jsonl").open("a", encoding="utf8") as f:
            f.write(json.dumps(dict(etiqueta=etiqueta, s=round(segundos, 2), entrada=ent, salida=sal, fin=fin,
                                    pensamiento=len(pensamiento), herramientas=[c[1] for c in llamadas]), ensure_ascii=False) + "\n")
        hecho = "pide " + ", ".join(c[1] for c in llamadas) if llamadas else " ".join(texto.split())[:90]
        print(f"    {time.strftime('%H:%M:%S')} {etiqueta} ({segundos:.0f} s): {hecho}", flush=True)
        return dict(texto=texto, llamadas=llamadas, crudo=crudo, fin=fin, s=segundos, entrada=ent, salida=sal)

    def pedir(self, usuario: str, etiqueta: str, sistema: str | None = None, **opciones) -> str:
        mensajes = [{"role": "system", "content": sistema}] if sistema else []
        return self.mensaje(mensajes + [{"role": "user", "content": usuario}], etiqueta, **opciones)["texto"]


# ---------------------------------------------------------------- embeddings en CPU, para no quitar VRAM al modelo
_cache: dict[str, list[float]] = {}


def vectores(textos: list[str]) -> list[list[float]]:
    faltan = [t for t in dict.fromkeys(textos) if t not in _cache]
    for i in range(0, len(faltan), 16):
        lote = faltan[i:i + 16]
        r = pedir(OLLAMA + "/api/embed", dict(model="embeddinggemma", input=lote, options=dict(num_gpu=0), keep_alive="60m"))
        _cache.update(zip(lote, r["embeddings"]))
    return [_cache[t] for t in textos]


# ---------------------------------------------------------------- sandbox: WSL + bwrap, sin red ni acceso al disco
def wsl(ruta: Path | str) -> str:
    ruta = str(ruta).replace("\\", "/")
    return f"/mnt/{ruta[0].lower()}{ruta[2:]}"


PYTEST = Path(os.environ["LOCALAPPDATA"]) / "comparativa-pytest"
ARRANQUE = ("import sys,shutil,subprocess;shutil.copytree('/repo','/tmp/repo');"
            "open('/tmp/repo/test_generado.py','w').write(sys.stdin.read());"
            "p=subprocess.run([sys.executable,'-m','pytest','-q','-p','no:cacheprovider','test_generado.py'],cwd='/tmp/repo',"
            "capture_output=True,text=True,timeout=60);print((p.stdout+p.stderr)[-2500:]);sys.exit(p.returncode)")


def pytest_aislado(codigo: str) -> dict:
    """Ejecuta código de prueba escrito por un modelo contra una copia del repositorio de tarifas."""
    orden = ["wsl", "-e", "bwrap", "--ro-bind", "/usr", "/usr", "--symlink", "usr/lib", "/lib", "--symlink", "usr/lib64", "/lib64",
             "--symlink", "usr/bin", "/bin", "--proc", "/proc", "--dev", "/dev", "--tmpfs", "/tmp",
             "--ro-bind", wsl(RAIZ / "datos/atlantica/codigo"), "/repo", "--ro-bind", wsl(PYTEST), "/pt",
             "--setenv", "PYTHONPATH", "/pt:/tmp/repo", "--setenv", "PYTHONUTF8", "1", "--unshare-all", "--die-with-parent", "--chdir", "/tmp",
             "/usr/bin/python3", "-c", ARRANQUE]
    try:
        p = subprocess.run(orden, input=codigo, capture_output=True, text=True, encoding="utf8", errors="replace", timeout=90)
    except subprocess.TimeoutExpired:
        return dict(exito=False, resumen="tiempo agotado", salida="")
    salida = (p.stdout + p.stderr).strip()
    lineas = [l for l in salida.splitlines() if l.strip()]
    return dict(exito=p.returncode == 0, resumen=lineas[-1] if lineas else "", salida=salida[-1800:])


def extraer_json(texto: str):
    """Primer objeto o lista JSON del texto. Lanza ValueError si no hay ninguno válido."""
    for bloque in re.findall(r"```(?:json|jsonl)?\s*\n(.*?)```", texto, re.S) + [texto]:
        bloque = bloque.strip()
        posiciones = [i for i in (bloque.find("["), bloque.find("{")) if i >= 0]
        if not posiciones:
            continue
        try:
            return json.JSONDecoder().raw_decode(bloque[min(posiciones):])[0]
        except ValueError:
            continue
    raise ValueError("sin JSON válido")


def extraer_codigo(texto: str) -> str:
    bloques = re.findall(r"```(?:python|py)?\s*\n(.*?)```", texto, re.S)
    return max(bloques, key=len) if bloques else texto
