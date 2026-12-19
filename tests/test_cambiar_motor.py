import os
import shutil
import subprocess
import sys

import pytest
from dotenv import dotenv_values

import cambiar_motor


def test_cambiar_motor_conserva_configuracion_ajena(tmp_path):
    env = tmp_path / ".env"
    env.write_text(
        "# Configuración personal\nLLM_BASE_URL=anterior\nCHAT_MODEL=viejo\n"
        "CHAT_MODEL=duplicado\nOTRA_CLAVE=conservar\n",
        encoding="utf-8",
    )

    cambiar_motor.guardar_configuracion(env, tmp_path / ".env.example", cambiar_motor.MOTORES["lmstudio"])
    datos = dotenv_values(env)

    assert all(datos[clave] == valor for clave, valor in cambiar_motor.MOTORES["lmstudio"].items())
    assert datos["OTRA_CLAVE"] == "conservar"
    assert "# Configuración personal" in env.read_text(encoding="utf-8")

    cambiar_motor.guardar_configuracion(env, tmp_path / ".env.example", cambiar_motor.MOTORES["ollama"])
    datos = dotenv_values(env)
    assert all(datos[clave] == valor for clave, valor in cambiar_motor.MOTORES["ollama"].items())
    assert datos["OTRA_CLAVE"] == "conservar"


def test_crea_env_desde_ejemplo(tmp_path):
    ejemplo = tmp_path / ".env.example"
    ejemplo.write_text("LLM_TIMEOUT=42\n", encoding="utf-8")
    env = tmp_path / ".env"

    cambiar_motor.guardar_configuracion(env, ejemplo, cambiar_motor.MOTORES["ollama"])

    datos = dotenv_values(env)
    assert datos["LLM_TIMEOUT"] == "42"
    assert datos["CHAT_MODEL"] == "granite4:micro"


def test_error_al_guardar_no_modifica_env(tmp_path, monkeypatch):
    env = tmp_path / ".env"
    original = "LLM_BASE_URL=original\n"
    env.write_text(original, encoding="utf-8")

    def fallar(*args, **kwargs):
        raise OSError("Error de escritura")

    monkeypatch.setattr(cambiar_motor, "set_key", fallar)
    with pytest.raises(OSError, match="Error de escritura"):
        cambiar_motor.guardar_configuracion(env, tmp_path / ".env.example", cambiar_motor.MOTORES["ollama"])
    assert env.read_text(encoding="utf-8") == original
    assert list(tmp_path.iterdir()) == [env]


def test_opcion_invalida_no_modifica_env(tmp_path, monkeypatch, capsys):
    env = tmp_path / ".env"
    env.write_text("LLM_BASE_URL=original\n", encoding="utf-8")
    monkeypatch.setattr(cambiar_motor, "RAIZ", tmp_path)
    monkeypatch.setattr("sys.argv", ["cambiar_motor.py"])
    monkeypatch.setattr("builtins.input", lambda _: "3")

    assert cambiar_motor.main() == 1
    assert "Opción no válida" in capsys.readouterr().err
    assert env.read_text(encoding="utf-8") == "LLM_BASE_URL=original\n"


def test_programa_interactivo_y_modelos_personalizados(tmp_path):
    script = tmp_path / "cambiar_motor.py"
    shutil.copyfile(cambiar_motor.RAIZ / "cambiar_motor.py", script)
    (tmp_path / ".env.example").write_text("LLM_TIMEOUT=42\n", encoding="utf-8")

    entorno = {**os.environ, "PYTHONIOENCODING": "utf-8"}  # la consola de Windows no usa UTF-8 por defecto
    resultado = subprocess.run(
        [sys.executable, str(script)],
        env=entorno,
        input="1\n",
        text=True,
        encoding="utf-8",
        capture_output=True,
        check=True,
    )
    assert "Motor seleccionado: ollama" in resultado.stdout
    assert dotenv_values(tmp_path / ".env")["LLM_BASE_URL"] == "http://localhost:11434/v1"

    subprocess.run(
        [sys.executable, str(script), "lmstudio", "--chat", "mi-modelo", "--embeddings", "mi-embedding"],
        env=entorno,
        text=True,
        encoding="utf-8",
        capture_output=True,
        check=True,
    )
    datos = dotenv_values(tmp_path / ".env")
    assert datos["LLM_BASE_URL"] == "http://localhost:1234/v1"
    assert datos["CHAT_MODEL"] == "mi-modelo"
    assert datos["EMBED_MODEL"] == "mi-embedding"
    assert datos["LLM_TIMEOUT"] == "42"
