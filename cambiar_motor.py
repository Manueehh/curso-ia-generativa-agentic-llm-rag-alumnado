"""Cambia la configuración local del curso entre Ollama y LM Studio."""

from __future__ import annotations

import argparse
import os
import shutil
import sys
import tempfile
from pathlib import Path

from dotenv import set_key

RAIZ = Path(__file__).resolve().parent
MOTORES = {
    "ollama": {
        "LLM_BASE_URL": "http://localhost:11434/v1",
        "LLM_API_KEY": "ollama",
        "CHAT_MODEL": "granite4:micro",
        "EMBED_MODEL": "embeddinggemma",
    },
    "lmstudio": {
        "LLM_BASE_URL": "http://localhost:1234/v1",
        "LLM_API_KEY": "lm-studio",
        "CHAT_MODEL": "qwen/qwen3.5-2b",
        "EMBED_MODEL": "text-embedding-nomic-embed-text-v1.5",
    },
}


def guardar_configuracion(env: Path, ejemplo: Path, valores: dict[str, str]) -> None:
    """Actualiza las variables seleccionadas sin perder el resto del fichero."""
    origen = env if env.exists() else ejemplo
    descriptor, nombre = tempfile.mkstemp(prefix=".env-", dir=env.parent)
    os.close(descriptor)
    temporal = Path(nombre)
    try:
        shutil.copyfile(origen, temporal)
        for clave, valor in valores.items():
            set_key(temporal, clave, valor, encoding="utf-8")
        shutil.copymode(origen, temporal)
        os.replace(temporal, env)
    finally:
        temporal.unlink(missing_ok=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("motor", nargs="?", choices=MOTORES, help="Motor a utilizar")
    parser.add_argument("--chat", help="Identificador del modelo de chat")
    parser.add_argument("--embeddings", help="Identificador del modelo de embeddings")
    args = parser.parse_args()

    motor = args.motor
    if motor is None:
        print("Elige el motor para los ejercicios:\n  1. Ollama\n  2. LM Studio")
        try:
            opcion = input("Opción (1 o 2): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nOperación cancelada.", file=sys.stderr)
            return 1
        motor = {"1": "ollama", "2": "lmstudio"}.get(opcion)
        if motor is None:
            print("Opción no válida; no se ha cambiado la configuración.", file=sys.stderr)
            return 1

    valores = MOTORES[motor].copy()
    if args.chat is not None:
        valores["CHAT_MODEL"] = args.chat
    if args.embeddings is not None:
        valores["EMBED_MODEL"] = args.embeddings
    if not valores["CHAT_MODEL"].strip() or not valores["EMBED_MODEL"].strip():
        print("Los identificadores de modelo no pueden estar vacíos.", file=sys.stderr)
        return 1

    try:
        guardar_configuracion(RAIZ / ".env", RAIZ / ".env.example", valores)
    except OSError as error:
        print(f"No se ha podido guardar la configuración: {error}", file=sys.stderr)
        return 1
    print(f"\nMotor seleccionado: {motor}")
    print(f"Servidor: {valores['LLM_BASE_URL']}")
    print(f"Chat: {valores['CHAT_MODEL']}")
    print(f"Embeddings: {valores['EMBED_MODEL']}")
    print("Arranca el servidor y carga o instala los modelos si es necesario.")
    print("Reinicia los programas que ya estaban abiertos para que lean la nueva configuración.")
    print("Si cambia el modelo de embeddings, reconstruye los índices existentes.")
    print("Las variables de entorno ya definidas pueden prevalecer sobre .env.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
