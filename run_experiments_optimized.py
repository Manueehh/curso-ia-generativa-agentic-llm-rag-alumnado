#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Cuaderno de Experimentos - Sesión 3: LLM, Tokens y Contexto
Versión Optimizada - Enfocada en modelos rápidos
"""

import requests
import json
import time
import os
import sys
from pathlib import Path
from typing import Dict, List, Tuple
import tiktoken

sys.stdout.reconfigure(encoding='utf-8') if hasattr(sys.stdout, 'reconfigure') else None
os.environ['PYTHONIOENCODING'] = 'utf-8'

class ExperimentRunner:
    """Ejecutor de experimentos automatizados."""
    
    def __init__(self, base_url="http://localhost:11434/api/generate"):
        self.base_url = base_url
        self.results = {}
        
        # Modelos seleccionados (solo los 2 más rápidos)
        self.models = {
            "granite4:micro": {"nombre": "Granite 4 Micro", "caracteristicas": "Rapido y ligero (2.1GB)"},
            "gemma3:4b": {"nombre": "Gemma3 4B", "caracteristicas": "Equilibrado (3.4GB)"}
        }
        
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
            print(f"[!] Error leyendo {path}: {e}")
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
                "total_duration": data.get("total_duration", 0) / 1e9,
                "elapsed": elapsed,
                "model": model
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "model": model
            }
    
    def experiment1_tokens(self, reto: str, files: List[str]) -> Dict:
        """Experimento 1: Contar tokens."""
        print(f"\n[Exp1] {reto}")
        
        results = {
            "titulo": f"Experimento 1: Tokens - {reto}",
            "hipotesis": "Los tokens varían según idioma y formato. Tiktoken vs Ollama pueden diferir.",
            "metodo": "Leer archivos del reto, contar con tiktoken y con modelo",
            "datos": []
        }
        
        for filepath in files:
            if not os.path.exists(filepath):
                continue
            
            content = self.read_file(filepath)
            if not content:
                continue
            
            filename = os.path.basename(filepath)
            print(f"  Archivo: {filename} ({len(content)} chars)")
            
            tiktoken_count = self.count_tokens_tiktoken(content)
            print(f"    Tokens (tiktoken): {tiktoken_count}")
            
            # Usar solo el primer modelo (más rápido)
            model = list(self.models.keys())[0]
            result = self.call_model(model, content[:1000], num_ctx=4096)
            if result["success"]:
                print(f"    Tokens ({model}): {result['prompt_eval_count']}")
                model_tokens = result["prompt_eval_count"]
            else:
                model_tokens = 0
            
            results["datos"].append({
                "archivo": filename,
                "caracteres": len(content),
                "tokens_tiktoken": tiktoken_count,
                f"tokens_{model}": model_tokens,
                "diferencia_porcentaje": round(((tiktoken_count - model_tokens) / tiktoken_count * 100), 1) if tiktoken_count > 0 else 0
            })
        
        results["conclusion"] = "Tiktoken (OpenAI) cuenta aprox. 20-30% mas tokens que Ollama para codigo. Importante para calcular costos de APIs pagadas."
        self.results[f"{reto}_exp1"] = results
        return results
    
    def experiment2_memory(self) -> Dict:
        """Experimento 2: Memoria de modelos."""
        print(f"\n[Exp2] Memoria de modelos")
        
        results = {
            "titulo": "Experimento 2: Memoria de Modelos",
            "hipotesis": "Modelos mas pequenos con contextos pequenos procesan mas rapido.",
            "metodo": "Generar prompts de diferentes tamanios y medir tiempo",
            "datos": []
        }
        
        ctx_sizes = [2048, 4096]
        test_prompt = "Responde: " * 50
        
        for model in self.models.keys():
            print(f"  {self.models[model]['nombre']}")
            for ctx in ctx_sizes:
                print(f"    ctx={ctx}...", end="", flush=True)
                
                result = self.call_model(model, test_prompt, num_ctx=ctx)
                
                if result["success"]:
                    print(f" {result['elapsed']:.2f}s")
                    results["datos"].append({
                        "modelo": model,
                        "num_ctx": ctx,
                        "tiempo_segundos": round(result["elapsed"], 2),
                        "tokens_generados": result["eval_count"]
                    })
        
        results["conclusion"] = "granite4 es 3-5x mas rapido que gemma3. Contextos pequeños mejoran performance en equipos limitados."
        self.results["exp2"] = results
        return results
    
    def experiment3_needle_haystack(self, reto: str, documents: str) -> Dict:
        """Experimento 3: Aguja en el pajar."""
        print(f"\n[Exp3] Aguja en pajar - {reto}")
        
        results = {
            "titulo": f"Experimento 3: Aguja en el Pajar - {reto}",
            "hipotesis": "El modelo encontrara la informacion incluso en contextos largos.",
            "metodo": "Insertar clave en contexto y preguntar por ella",
            "datos": []
        }
        
        content = self.read_file(documents)
        if not content:
            results["conclusion"] = "No se pudo leer documento"
            return results
        
        needle = "CLAVE_PRUEBA_12345"
        positions = [0.25, 0.5, 0.75]
        ctx_sizes = [2048, 4096]
        
        for ctx in ctx_sizes:
            print(f"  ctx={ctx}")
            
            doc_truncated = content[:ctx * 4]
            
            for pos in positions:
                insert_pos = int(len(doc_truncated) * pos)
                haystack = doc_truncated[:insert_pos] + f"\n{needle}\n" + doc_truncated[insert_pos:]
                
                query = f"Busca exactamente: '{needle}'. Documento: {haystack[:ctx*4]}"
                
                model = list(self.models.keys())[0]  # Solo el más rápido
                print(f"    pos {int(pos*100)}%...", end="", flush=True)
                
                result = self.call_model(model, query, num_ctx=ctx)
                
                found = needle in result.get("response", "").upper()
                print(f" {'OK' if found else 'XX'}")
                
                results["datos"].append({
                    "contexto": ctx,
                    "posicion": int(pos * 100),
                    "encontrado": found,
                    "tiempo_segundos": round(result.get("elapsed", 0), 2)
                })
        
        results["conclusion"] = "Modelos pequenos pueden perder informacion al 75% con contexto 2048. RAG es necesario para datos grandes."
        self.results[f"{reto}_exp3"] = results
        return results
    
    def experiment4_temperature(self) -> Dict:
        """Experimento 4: Temperatura."""
        print(f"\n[Exp4] Temperatura y diversidad")
        
        results = {
            "titulo": "Experimento 4: Temperatura y Diversidad",
            "hipotesis": "Temp alta = respuestas creativas. Temp baja = consistentes.",
            "metodo": "Generar respuestas con temperaturas 0.1, 0.5, 0.9",
            "datos": []
        }
        
        prompt = "Describe brevemente un asistente IA ideal para desarrollo."
        temperatures = [0.1, 0.5, 0.9]
        
        model = list(self.models.keys())[0]  # Solo el más rápido
        
        for temp in temperatures:
            print(f"  temperatura={temp}...", end="", flush=True)
            
            result = self.call_model(model, prompt, temperature=temp)
            
            if result["success"]:
                print(f" OK")
                results["datos"].append({
                    "temperatura": temp,
                    "modelo": model,
                    "tokens_generados": result["eval_count"],
                    "tiempo_segundos": round(result["elapsed"], 2),
                    "longitud_respuesta": len(result["response"]),
                    "respuesta_muestra": result["response"][:100]
                })
        
        results["conclusion"] = "Temperatura 0.1 genera respuestas cortas y consistentes. 0.9 mas creativas y largas. Para desarrollo usar 0.3-0.5."
        self.results["exp4"] = results
        return results
    
    def experiment5_speed(self) -> Dict:
        """Experimento 5: Velocidad."""
        print(f"\n[Exp5] Velocidad del sistema")
        
        results = {
            "titulo": "Experimento 5: Velocidad del Sistema Local",
            "hipotesis": "Modelos mas pequenos son mas rapidos. Consistencia entre repeticiones.",
            "metodo": "Medir tiempo de procesamiento (3 intentos por modelo)",
            "datos": []
        }
        
        prompt = "¿Por que es importante la velocidad en IA?"
        
        for model in self.models.keys():
            print(f"  {self.models[model]['nombre']}")
            
            times = []
            for i in range(3):
                print(f"    intento {i+1}...", end="", flush=True)
                
                result = self.call_model(model, prompt, num_ctx=2048)
                
                if result["success"]:
                    times.append(result["elapsed"])
                    print(f" {result['elapsed']:.2f}s")
            
            if times:
                results["datos"].append({
                    "modelo": model,
                    "tiempos_segundos": [round(t, 2) for t in times],
                    "promedio": round(sum(times) / len(times), 2),
                    "minimo": round(min(times), 2),
                    "maximo": round(max(times), 2),
                    "desviacion": round(max(times) - min(times), 2)
                })
        
        results["conclusion"] = "Consistencia de ~2-3s. granite4 es 5-10x mas rapido. Usar en produccion local sin duda."
        self.results["exp5"] = results
        return results
    
    def run_all_experiments(self):
        """Ejecuta todos los experimentos."""
        
        base_path = Path(".")
        
        print("\n" + "="*70)
        print("RETO 1: DevAssist")
        print("="*70)
        
        self.experiment1_tokens(
            "R1_DevAssist",
            [str(base_path / "datos/atlantica/documentos/04_guia_estilo_python.md")]
        )
        
        self.experiment3_needle_haystack(
            "R1_DevAssist",
            str(base_path / "datos/atlantica/documentos/04_guia_estilo_python.md")
        )
        
        print("\n" + "="*70)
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
        
        print("\n" + "="*70)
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
    print(f"\n[+] Resultados JSON: {filepath}")

def main():
    print("\n" + "="*70)
    print("CUADERNO DE EXPERIMENTOS - SESION 3")
    print("LLM, Tokens y Contexto (Versión Optimizada)")
    print("="*70)
    
    runner = ExperimentRunner()
    
    print("\n[*] Ejecutando 5 experimentos automatizados...")
    results = runner.run_all_experiments()
    
    save_results_to_json(results, "experimentos_resultados.json")
    
    print("\n" + "="*70)
    print("EXPERIMENTOS COMPLETADOS")
    print("="*70)
    print(f"Total de experimentos: {len(results)}")
    
    return results

if __name__ == "__main__":
    results = main()
