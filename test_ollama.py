#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Script para probar modelos en Ollama y analizar el entorno."""

import requests
import json
import time
import sys
import os
from typing import Dict, List

# Configurar encoding UTF-8
sys.stdout.reconfigure(encoding='utf-8') if hasattr(sys.stdout, 'reconfigure') else None
os.environ['PYTHONIOENCODING'] = 'utf-8'

def test_model(model: str, prompt: str, num_ctx: int = 2048) -> Dict:
    """Prueba un modelo con una consulta."""
    url = "http://localhost:11434/api/generate"
    
    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False,
        "num_ctx": num_ctx
    }
    
    try:
        start = time.time()
        response = requests.post(url, json=payload, timeout=60)
        elapsed = time.time() - start
        
        data = response.json()
        
        return {
            "model": model,
            "success": True,
            "response": data.get("response", "")[:100],
            "eval_count": data.get("eval_count", 0),
            "prompt_eval_count": data.get("prompt_eval_count", 0),
            "time_seconds": elapsed,
            "total_duration_ns": data.get("total_duration", 0)
        }
    except Exception as e:
        return {
            "model": model,
            "success": False,
            "error": str(e)
        }

def main():
    print("=" * 70)
    print("ANÁLISIS DEL ENTORNO OLLAMA")
    print("=" * 70)
    
    # Comprobar conexión
    try:
        response = requests.get("http://localhost:11434/api/tags", timeout=5)
        tags = response.json()
        print(f"\n[+] Ollama accesible")
        print(f"[+] Modelos disponibles: {len(tags.get('models', []))}")
        for model in tags.get('models', []):
            print(f"    - {model['name']}: {model['size']} bytes")
    except Exception as e:
        print(f"[-] Error conectando a Ollama: {e}")
        return
    
    # Probar modelos
    models_to_test = ["qwen3:4b", "gemma3:4b", "granite4:micro"]
    test_prompt = "¿Cuál es la capital de Francia?"
    
    print("\n" + "=" * 70)
    print("PRUEBAS DE MODELOS")
    print("=" * 70)
    
    results = []
    for model in models_to_test:
        print(f"\nProbando {model}...")
        result = test_model(model, test_prompt)
        results.append(result)
        
        if result["success"]:
            print(f"  [+] Respuesta: {result['response']}")
            print(f"  [+] Tokens generados: {result['eval_count']}")
            print(f"  [+] Tiempo: {result['time_seconds']:.2f}s")
        else:
            print(f"  [-] Error: {result.get('error', 'Unknown error')}")
    
    # Análisis y recomendación
    print("\n" + "=" * 70)
    print("ANÁLISIS Y RECOMENDACIONES")
    print("=" * 70)
    
    successful = [r for r in results if r["success"]]
    
    if successful:
        print(f"\nModelos funcionales: {len(successful)}")
        
        # Ordenar por velocidad
        sorted_by_speed = sorted(successful, key=lambda x: x["time_seconds"])
        print("\nOrdenados por velocidad (mas rapido primero):")
        for i, r in enumerate(sorted_by_speed, 1):
            print(f"  {i}. {r['model']}: {r['time_seconds']:.2f}s")
        
        # Recomendación
        print("\n[*] RECOMENDACION PARA LOS EXPERIMENTOS:")
        print(f"  Modelo 1 (Equilibrado): {sorted_by_speed[0]['model']}")
        if len(sorted_by_speed) > 1:
            print(f"  Modelo 2 (Alternativa): {sorted_by_speed[1]['model']}")
        if len(sorted_by_speed) > 2:
            print(f"  Modelo 3 (Diversidad): {sorted_by_speed[2]['model']}")
    else:
        print("\n[-] No hay modelos funcionales")
        
    print("\n" + "=" * 70)

if __name__ == "__main__":
    main()
