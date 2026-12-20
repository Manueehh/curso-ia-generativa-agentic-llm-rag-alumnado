"""Ejecuta todos los modelos, uno a uno, y mide velocidad y memoria. Reanudable.

    python orquestar.py [modelo ...]
"""
import json
import subprocess
import sys
import threading
import time
import urllib.request

from motor import AQUI, COLIBRI, MODELOS, OLLAMA, RESULTADOS, Modelo, pedir, wsl

ORDEN = ["granite4-micro", "qwen36-35b", "qwen3-8b", "inkling2-mini", "gemma4-12b", "qwen3-coder-30b", "qwen38-flash-next-iq2xs"]


def log(t):
    print(time.strftime("%H:%M:%S"), t, flush=True)


def gpu():
    return int(subprocess.run(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"], capture_output=True, text=True).stdout.split()[0])


def ram_wsl():
    r = subprocess.run(["wsl", "-e", "bash", "-c", "free -m | sed -n 2p"], capture_output=True, text=True).stdout.split()
    return int(r[2])


def colibri_activo():
    try:
        with urllib.request.urlopen(COLIBRI + "/models", timeout=4):
            return True
    except OSError:
        return False


def parar_colibri():
    subprocess.run(["wsl", "-e", "bash", wsl(AQUI / "colibri.sh"), "parar"])
    for _ in range(60):
        if not colibri_activo() and gpu() < 3000:
            return
        time.sleep(2)
    raise RuntimeError("Colibri no ha liberado la GPU")


def iniciar(clave):
    """Segundos de carga."""
    for m in pedir(OLLAMA + "/api/ps")["models"]:
        if m["name"] != "embeddinggemma:latest":
            subprocess.run(["ollama", "stop", m["name"]], capture_output=True)
    t = time.time()
    if MODELOS[clave]["motor"] == "colibri":
        proceso = subprocess.Popen(["wsl", "-e", "bash", wsl(AQUI / "colibri.sh"), "iniciar", clave])
        while not colibri_activo():
            if proceso.poll() is not None:
                raise RuntimeError(f"Colibri terminó al cargar {clave}")
            if time.time() - t > 2400:
                raise RuntimeError("carga demasiado larga")
            time.sleep(3)
    Modelo(clave).pedir("hola", "calentamiento", max_tokens=2)
    return round(time.time() - t, 1)


def velocidad(m):
    """Decodificación y lectura del prompt, con tres repeticiones. Los textos varían para evitar la caché de prefijos."""
    filas = []
    for i in range(3):
        largo = "\n".join(f"({i}-{j}) El almacén {j * 7 + i} revisa su inventario antes del primer reparto." for j in range(330))
        a = m.mensaje([{"role": "user", "content": f"{largo}\n¿De qué trata el texto? Responde con una palabra."}], "velocidad", max_tokens=1)
        b = m.mensaje([{"role": "user", "content": f"Versión {i}. Explica con detalle qué es la logística inversa."}], "velocidad", max_tokens=300)
        filas.append(dict(entrada_tokens=a["entrada"], lectura_tok_s=round(a["entrada"] / a["s"], 1), salida_tokens=b["salida"], generacion_tok_s=round(b["salida"] / b["s"], 1)))
    return filas


def main():
    for clave in sys.argv[1:] or ORDEN:
        marca = RESULTADOS / clave / "rendimiento.json"
        es_colibri = MODELOS[clave]["motor"] == "colibri"
        try:
            base = ram_wsl() if es_colibri else None
            carga = iniciar(clave)
            log(f"{clave}: cargado en {carga} s")
            m = Modelo(clave)
            if not marca.exists():
                v = velocidad(m)
                datos = dict(carga_s=carga, vram_mib=gpu(), velocidad=v)
                if es_colibri:
                    datos["ram_mib"] = ram_wsl() - base
                else:
                    x = next(x for x in pedir(OLLAMA + "/api/ps")["models"] if x["name"] == m.id)
                    datos |= dict(total_mib=x["size"] // 2**20, en_gpu_mib=x["size_vram"] // 2**20)
                marca.write_text(json.dumps(datos, indent=1), encoding="utf8")
                log(json.dumps(datos))
            subprocess.run([sys.executable, "-X", "utf8", "practicas.py", clave], cwd=AQUI)
        except Exception as error:
            log(f"ERROR {clave}: {type(error).__name__}: {error}")
        finally:
            if es_colibri:
                try:
                    parar_colibri()
                except RuntimeError as error:
                    log(f"ERROR al parar: {error}")
                    return
    log("FIN")


if __name__ == "__main__":
    main()
