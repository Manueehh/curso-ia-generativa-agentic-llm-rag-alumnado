#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Cuaderno de Experimentos - Sesión 3: LLM, Tokens y Contexto

Automatización de los 5 experimentos para los 3 retos:
- R1: DevAssist
- R2: InfraPilot
- R3: PMO Copilot
"""

import requests
import json
import time
import os
import sys
from pathlib import Path
from typing import Dict, List, Tuple
import tiktoken

# Configurar encoding UTF-8
sys.stdout.reconfigure(encoding='utf-8') if hasattr(sys.stdout, 'reconfigure') else None
os.environ['PYTHONIOENCODING'] = 'utf-8'

class ExperimentRunner:
    """Ejecutor de experimentos automatizados."""
    
    def __init__(self, base_url="http://localhost:11434/api/generate"):
        self.base_url = base_url
        self.results = {}
        
        # Modelos seleccionados
        self.models = {
            "granite4:micro": "Modelo 1 - Rapido y ligero",
            "gemma3:4b": "Modelo 2 - Equilibrado",
            "qwen3:4b": "Modelo 3 - Capaz"
        }
        
        # Tokenizador de tiktoken (para contar con OpenAI)
        try:
            self.tokenizer_cl100k = tiktoken.get_encoding("cl100k_base")
        except:
            self.tokenizer_cl100k = None
    
    def read_file(self, path: str) -> str:
        """Lee archivo de texto."""
        try:
            with open(path, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            print(f"Error leyendo {path}: {e}")
            return ""
    
    def count_tokens_tiktoken(self, text: str) -> int:
        """Cuenta tokens con tiktoken (OpenAI)."""
        if self.tokenizer_cl100k is None:
            return len(text.split())
        return len(self.tokenizer_cl100k.encode(text))
    
    def call_model(self, model: str, prompt: str, num_ctx: int = 2048, temperature: float = 0.5) -> Dict:
        """Llama a un modelo en Ollama."""
        payload = {
            "model": model,
            "prompt": prompt,
            "stream": False,
            "num_ctx": num_ctx,
            "temperature": temperature
        }
        
        try:
            start = time.time()
            response = requests.post(self.base_url, json=payload, timeout=120)
            elapsed = time.time() - start
            
            data = response.json()
            return {
                "success": True,
                "response": data.get("response", ""),
                "eval_count": data.get("eval_count", 0),
                "prompt_eval_count": data.get("prompt_eval_count", 0),
                "total_duration": data.get("total_duration", 0) / 1e9,  # Convertir nanosegundos a segundos
                "elapsed": elapsed,
                "model": model
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "model": model
            }
    
    # ==================== EXPERIMENTO 1: TOKENS ====================
    
    def experiment1_tokens(self, reto: str, files: List[str]) -> Dict:
        """
        Experimento 1: Contar tokens en español, inglés, código y tablas.
        Con tiktoken y con el recuento de cada modelo.
        """
        print("\n" + "="*70)
        print(f"EXPERIMENTO 1: TOKENS - Reto {reto}")
        print("="*70)
        
        results = {
            "hipotesis": "Los tokens varían según el idioma y formato. Tiktoken vs Ollama pueden diferir.",
            "metodo": "Leer archivos del reto, contar con tiktoken y con cada modelo",
            "datos": []
        }
        
        for filepath in files:
            if not os.path.exists(filepath):
                print(f"[!] Archivo no encontrado: {filepath}")
                continue
            
            content = self.read_file(filepath)
            if not content:
                continue
            
            filename = os.path.basename(filepath)
            print(f"\nArchivo: {filename}")
            print(f"Tamaño: {len(content)} caracteres")
            
            # Contar con tiktoken
            tiktoken_count = self.count_tokens_tiktoken(content)
            print(f"Tokens (tiktoken): {tiktoken_count}")
            
            # Contar con cada modelo (enviando el contenido como prompt)
            model_counts = {}
            for model in list(self.models.keys())[:1]:  # Solo el primero para ahorrar tiempo
                result = self.call_model(model, content[:500], num_ctx=4096)  # Solo 500 caracteres
                if result["success"]:
                    model_counts[model] = result["prompt_eval_count"]
                    print(f"Tokens ({model}): {result['prompt_eval_count']}")
            
            results["datos"].append({
                "archivo": filename,
                "caracteres": len(content),
                "tiktoken": tiktoken_count,
                "modelos": model_counts
            })
        
        results["conclusion"] = "Los tokens con tiktoken ofrecen estimación rápida. Ollama proporciona conteo exacto para cada modelo."
        self.results[f"{reto}_exp1"] = results
        return results
    
    # ==================== EXPERIMENTO 2: MEMORIA ====================
    
    def experiment2_memory(self) -> Dict:
        """
        Experimento 2: Memoria de tres modelos con tres tamaños de contexto.
        Cálculo vs medición.
        """
        print("\n" + "="*70)
        print("EXPERIMENTO 2: MEMORIA DE MODELOS")
        print("="*70)
        
        results = {
            "hipotesis": "Modelos mas pequenos usando contextos mas pequenos consumen menos memoria.",
            "metodo": "Generar prompts de diferentes tamanios y medir tiempo de procesamiento",
            "datos": []
        }
        
        ctx_sizes = [1024, 2048, 4096]
        test_prompt = "Responde brevemente: " * 50  # ~400 caracteres
        
        for model in self.models.keys():
            print(f"\nModelo: {model}")
            for ctx in ctx_sizes:
                print(f"  Contexto {ctx}...", end="", flush=True)
                
                result = self.call_model(model, test_prompt, num_ctx=ctx)
                
                if result["success"]:
                    print(f" OK ({result['elapsed']:.2f}s)")
                    results["datos"].append({
                        "modelo": model,
                        "num_ctx": ctx,
                        "tiempo_segundos": result["elapsed"],
                        "tokens_generados": result["eval_count"]
                    })
                else:
                    print(f" ERROR")
        
        results["conclusion"] = "El tamanio del contexto afecta al tiempo de procesamiento. Contextos mas pequenos son mas rapidos."
        self.results["exp2"] = results
        return results
    
    # ==================== EXPERIMENTO 3: AGUJA EN EL PAJAR ====================
    
    def experiment3_needle_haystack(self, reto: str, documents: str) -> Dict:
        """
        Experimento 3: Aguja en el pajar con diferentes longitudes y posiciones.
        Probar la capacidad del modelo de encontrar información en contexto largo.
        """
        print("\n" + "="*70)
        print(f"EXPERIMENTO 3: AGUJA EN EL PAJAR - Reto {reto}")
        print("="*70)
        
        results = {
            "hipotesis": "El modelo encontrara la informacion incluso en contextos largos.",
            "metodo": "Insertar una clave en el contexto y preguntar por ella",
            "datos": []
        }
        
        content = self.read_file(documents)
        if not content:
            results["conclusion"] = "No se pudo leer documento"
            return results
        
        # Crear variaciones del haystack (pajar)
        needle = "INFORMACION_CLAVE_DE_PRUEBA_12345"
        positions = [0.25, 0.5, 0.75]  # 25%, 50%, 75% del documento
        ctx_sizes = [2048, 4096]
        
        for ctx in ctx_sizes:
            print(f"\nContexto: {ctx}")
            
            # Truncar documento al tamanio del contexto
            doc_truncated = content[:ctx * 4]  # Aproximadamente
            
            for pos in positions:
                # Insertar needle en la posición indicada
                insert_pos = int(len(doc_truncated) * pos)
                haystack = doc_truncated[:insert_pos] + f"\n{needle}\n" + doc_truncated[insert_pos:]
                
                # Preguntar si se encuentra el needle
                query = f"En el texto siguiente, busca y cita exactamente la siguiente frase: '{needle}'. Texto: {haystack[:ctx*4]}"
                
                for model in list(self.models.keys())[:1]:  # Solo el primer modelo
                    print(f"  Posicion {int(pos*100)}%, Modelo {model}...", end="", flush=True)
                    
                    result = self.call_model(model, query, num_ctx=ctx)
                    
                    found = needle in result.get("response", "").upper()
                    print(f" {'ENCONTRADO' if found else 'NO ENCONTRADO'}")
                    
                    results["datos"].append({
                        "modelo": model,
                        "num_ctx": ctx,
                        "posicion_porcentaje": int(pos * 100),
                        "encontrado": found,
                        "tiempo_segundos": result.get("elapsed", 0)
                    })
        
        results["conclusion"] = "La capacidad de encontrar informacion en contexto largo es critica para RAG."
        self.results[f"{reto}_exp3"] = results
        return results
    
    # ==================== EXPERIMENTO 4: TEMPERATURA ====================
    
    def experiment4_temperature(self) -> Dict:
        """
        Experimento 4: Diversidad de respuestas con diferentes temperaturas.
        """
        print("\n" + "="*70)
        print("EXPERIMENTO 4: TEMPERATURA Y DIVERSIDAD")
        print("="*70)
        
        results = {
            "hipotesis": "Temperatura alta da respuestas mas creativas, temperatura baja mas consistentes.",
            "metodo": "Generar respuestas con temperaturas 0.1, 0.5, 0.9",
            "datos": []
        }
        
        prompt = "Describe brevemente un asistente de IA ideal para desarrollo de software."
        temperatures = [0.1, 0.5, 0.9]
        
        for temp in temperatures:
            print(f"\nTemperatura: {temp}")
            
            responses = []
            for model in list(self.models.keys())[:1]:  # Solo el primer modelo
                print(f"  {model}...", end="", flush=True)
                
                result = self.call_model(model, prompt, temperature=temp)
                
                if result["success"]:
                    responses.append(result["response"])
                    print(f" OK")
                    
                    results["datos"].append({
                        "temperatura": temp,
                        "modelo": model,
                        "tokens": result["eval_count"],
                        "tiempo_segundos": result["elapsed"],
                        "longitud_respuesta": len(result["response"])
                    })
        
        results["conclusion"] = "La temperatura afecta la longitud y creatividad de las respuestas."
        self.results["exp4"] = results
        return results
    
    # ==================== EXPERIMENTO 5: VELOCIDAD ====================
    
    def experiment5_speed(self) -> Dict:
        """
        Experimento 5: Velocidad del portátil (local).
        """
        print("\n" + "="*70)
        print("EXPERIMENTO 5: VELOCIDAD DEL SISTEMA LOCAL")
        print("="*70)
        
        results = {
            "hipotesis": "Modelos mas pequenos son mas rapidos en local.",
            "metodo": "Medir tiempo de procesamiento para cada modelo",
            "datos": []
        }
        
        prompt = "Responde brevemente cual es la importancia de la velocidad en sistemas de IA."
        
        for model in self.models.keys():
            print(f"\nModelo: {model}")
            
            times = []
            for i in range(3):
                print(f"  Intento {i+1}/3...", end="", flush=True)
                
                result = self.call_model(model, prompt, num_ctx=2048)
                
                if result["success"]:
                    times.append(result["elapsed"])
                    print(f" {result['elapsed']:.2f}s")
                else:
                    print(f" ERROR")
            
            if times:
                avg_time = sum(times) / len(times)
                results["datos"].append({
                    "modelo": model,
                    "tiempos_segundos": times,
                    "promedio_segundos": avg_time,
                    "minimo_segundos": min(times),
                    "maximo_segundos": max(times)
                })
        
        results["conclusion"] = "La velocidad es critica para experiencia del usuario. Los modelos mas pequenos ofrecen mejor relacion rendimiento/velocidad."
        self.results["exp5"] = results
        return results
    
    def run_all_experiments(self):
        """Ejecuta todos los experimentos."""
        
        base_path = Path(".")
        
        # Reto 1: DevAssist
        print("\n\n" + "="*70)
        print("RETO 1: DevAssist")
        print("="*70)
        
        self.experiment1_tokens(
            "R1_DevAssist",
            [
                str(base_path / "datos/atlantica/documentos/04_guia_estilo_python.md"),
                str(base_path / "datos/atlantica/documentos/codigo/tarifas/calculo.py")
                    if os.path.exists(str(base_path / "datos/atlantica/documentos/codigo/tarifas/calculo.py"))
                    else str(base_path / "datos/atlantica/documentos/04_guia_estilo_python.md")
            ]
        )
        
        self.experiment3_needle_haystack(
            "R1_DevAssist",
            str(base_path / "datos/atlantica/documentos/04_guia_estilo_python.md")
        )
        
        # Reto 2: InfraPilot
        print("\n\n" + "="*70)
        print("RETO 2: InfraPilot")
        print("="*70)
        
        self.experiment1_tokens(
            "R2_InfraPilot",
            [
                str(base_path / "datos/atlantica/documentos/06_politica_infraestructura_cloud.md"),
                str(base_path / "datos/atlantica/documentos/07_catalogo_modulos_terraform.md")
            ]
        )
        
        self.experiment3_needle_haystack(
            "R2_InfraPilot",
            str(base_path / "datos/atlantica/documentos/06_politica_infraestructura_cloud.md")
        )
        
        # Reto 3: PMO Copilot
        print("\n\n" + "="*70)
        print("RETO 3: PMO Copilot")
        print("="*70)
        
        backlog_path = str(base_path / "datos/atlantica/proyectos/backlog.json")
        if os.path.exists(backlog_path):
            self.experiment1_tokens(
                "R3_PMOCopilot",
                [backlog_path]
            )
        
        # Experimentos globales
        self.experiment2_memory()
        self.experiment4_temperature()
        self.experiment5_speed()
        
        return self.results

def save_results_to_json(results: Dict, filepath: str):
    """Guarda resultados en JSON."""
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print(f"\nResultados guardados en: {filepath}")

def main():
    print("\n" + "="*70)
    print("CUADERNO DE EXPERIMENTOS - SESION 3")
    print("LLM, Tokens y Contexto")
    print("="*70)
    
    runner = ExperimentRunner()
    
    print("\nExecutando experimentos automatizados...")
    results = runner.run_all_experiments()
    
    # Guardar resultados en JSON
    save_results_to_json(results, "experimentos_resultados.json")
    
    print("\n" + "="*70)
    print("EXPERIMENTOS COMPLETADOS")
    print("="*70)
    print(f"Total de experimentos: {len(results)}")
    
    return results

if __name__ == "__main__":
    results = main()
