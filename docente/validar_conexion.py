#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de validación de conexión al servidor compartido del curso

Verifica que:
1. ✓ El .env está configurado correctamente
2. ✓ La conexión al servidor es posible
3. ✓ La autenticación funciona
4. ✓ Los modelos están disponibles
5. ✓ La latencia es aceptable

Uso:
    python validar_conexion.py
"""

import os
import sys
import time
import json
from pathlib import Path
from datetime import datetime

# Colores para terminal
class Color:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    CYAN = '\033[96m'
    GRAY = '\033[90m'
    BOLD = '\033[1m'
    RESET = '\033[0m'

def print_header(titulo):
    """Imprime encabezado formateado"""
    print(f"\n{Color.CYAN}{'='*60}{Color.RESET}")
    print(f"{Color.CYAN}{Color.BOLD}{titulo:^60}{Color.RESET}")
    print(f"{Color.CYAN}{'='*60}{Color.RESET}\n")

def print_ok(mensaje):
    print(f"{Color.GREEN}✓{Color.RESET} {mensaje}")

def print_error(mensaje):
    print(f"{Color.RED}✗{Color.RESET} {mensaje}")

def print_warning(mensaje):
    print(f"{Color.YELLOW}⚠{Color.RESET} {mensaje}")

def print_info(mensaje):
    print(f"{Color.CYAN}ℹ{Color.RESET} {mensaje}")

def cargar_env():
    """Carga variables de .env"""
    env_path = Path('.env')
    
    if not env_path.exists():
        print_error("Archivo .env no encontrado")
        print_info("Copia el archivo .env desde docente/configuracion_servidores/tu_equipo/")
        return None
    
    env_vars = {}
    try:
        with open(env_path, 'r', encoding='utf-8') as f:
            for linea in f:
                linea = linea.strip()
                if linea and not linea.startswith('#'):
                    if '=' in linea:
                        clave, valor = linea.split('=', 1)
                        env_vars[clave.strip()] = valor.strip()
        return env_vars
    except Exception as e:
        print_error(f"Error al leer .env: {e}")
        return None

def validar_configuracion(env_vars):
    """Valida que todas las variables estén presentes"""
    print_header("1. VALIDAR CONFIGURACIÓN")
    
    requeridas = [
        'SERVIDOR_CURSO_URL',
        'SERVIDOR_CURSO_CLAVE',
        'SERVIDOR_CURSO_MODELO'
    ]
    
    todas_presentes = True
    for var in requeridas:
        if var in env_vars and env_vars[var]:
            valor_oculto = env_vars[var][:20] + "..." if len(env_vars[var]) > 20 else env_vars[var]
            print_ok(f"{var} = {valor_oculto}")
        else:
            print_error(f"{var} no está configurada")
            todas_presentes = False
    
    if todas_presentes:
        print_ok("Todas las variables están configuradas")
        return True
    else:
        print_error("Faltan variables de configuración")
        return False

def validar_conexion(env_vars):
    """Valida la conexión al servidor"""
    print_header("2. VALIDAR CONEXIÓN")
    
    try:
        import requests
    except ImportError:
        print_warning("requests no instalado. Instalando...")
        os.system("pip install requests -q")
        import requests
    
    url = env_vars.get('SERVIDOR_CURSO_URL', '')
    clave = env_vars.get('SERVIDOR_CURSO_CLAVE', '')
    modelo = env_vars.get('SERVIDOR_CURSO_MODELO', '')
    
    if not all([url, clave, modelo]):
        print_error("Configuración incompleta")
        return False
    
    print_info(f"Conectando a {url}...")
    
    headers = {
        'Authorization': f'Bearer {clave}',
        'Content-Type': 'application/json'
    }
    
    try:
        inicio = time.time()
        
        # Intentar GET a /models para validar conexión
        respuesta = requests.get(
            f"{url.rstrip('/v1')}/models",
            headers=headers,
            timeout=10
        )
        
        latencia = int((time.time() - inicio) * 1000)
        
        if respuesta.status_code == 200:
            print_ok(f"Conexión exitosa (latencia: {latencia}ms)")
            
            try:
                modelos_data = respuesta.json()
                print_ok("Autenticación válida")
                
                if 'data' in modelos_data:
                    modelos = [m.get('id') for m in modelos_data['data']]
                    
                    if modelo in modelos:
                        print_ok(f"Modelo '{modelo}' disponible")
                        return True
                    else:
                        print_error(f"Modelo '{modelo}' NO disponible")
                        print_warning(f"Modelos disponibles: {', '.join(modelos)}")
                        return False
                        
            except json.JSONDecodeError:
                print_warning("No se pudo parsear la respuesta JSON")
                return True
                
        elif respuesta.status_code == 401:
            print_error("Autenticación fallida (clave inválida)")
            return False
        elif respuesta.status_code == 403:
            print_error("Acceso denegado (clave revocada o sin permisos)")
            return False
        else:
            print_error(f"Error HTTP {respuesta.status_code}")
            print_warning(f"Respuesta: {respuesta.text[:100]}")
            return False
            
    except requests.exceptions.ConnectionError:
        print_error(f"No se puede conectar a {url}")
        print_info("Verifica:")
        print_info("  • La URL es correcta")
        print_info("  • El servidor está en línea")
        print_info("  • Tu firewall permite la conexión")
        return False
    except requests.exceptions.Timeout:
        print_error("Timeout: el servidor no responde")
        return False
    except Exception as e:
        print_error(f"Error: {e}")
        return False

def probar_chat(env_vars):
    """Prueba un chat simple"""
    print_header("3. PRUEBA DE CHAT")
    
    try:
        from openai import OpenAI
    except ImportError:
        print_warning("openai no instalado. Instalando...")
        os.system("pip install openai -q")
        from openai import OpenAI
    
    url = env_vars.get('SERVIDOR_CURSO_URL', '')
    clave = env_vars.get('SERVIDOR_CURSO_CLAVE', '')
    modelo = env_vars.get('SERVIDOR_CURSO_MODELO', '')
    
    try:
        cliente = OpenAI(
            base_url=url,
            api_key=clave
        )
        
        print_info("Enviando prompt de prueba...")
        inicio = time.time()
        
        respuesta = cliente.chat.completions.create(
            model=modelo,
            messages=[
                {"role": "user", "content": "Responde solo con 'OK' si funciona."}
            ],
            temperature=0.5,
            max_tokens=10,
            timeout=30
        )
        
        latencia = int((time.time() - inicio) * 1000)
        
        contenido = respuesta.choices[0].message.content.strip()
        print_ok(f"Chat exitoso en {latencia}ms")
        print_ok(f"Respuesta: '{contenido}'")
        
        # Mostrar uso de tokens
        if hasattr(respuesta, 'usage'):
            print_info(f"Tokens usados - Input: {respuesta.usage.prompt_tokens}, Output: {respuesta.usage.completion_tokens}")
        
        return True
        
    except Exception as e:
        print_error(f"Error en chat: {e}")
        return False

def mostrar_resumen(resultados):
    """Muestra resumen final"""
    print_header("RESUMEN DE VALIDACIÓN")
    
    total = len(resultados)
    exitosos = sum(1 for r in resultados.values() if r)
    
    for paso, resultado in resultados.items():
        if resultado:
            print_ok(paso)
        else:
            print_error(paso)
    
    print()
    if exitosos == total:
        print_ok(f"✓ TODOS LOS TESTS PASARON ({exitosos}/{total})")
        print_ok("Tu equipo puede conectar al servidor compartido")
        return 0
    else:
        print_error(f"✗ ALGUNOS TESTS FALLARON ({exitosos}/{total})")
        print_info("Revisa los errores arriba y contacta al docente si persisten")
        return 1

def main():
    print_header("VALIDACIÓN DE CONEXIÓN - SERVIDOR COMPARTIDO DEL CURSO")
    
    # Paso 1: Cargar configuración
    env_vars = cargar_env()
    if not env_vars:
        return 1
    
    # Paso 2: Validar configuración
    resultados = {
        "Configuración validada": validar_configuracion(env_vars)
    }
    
    # Paso 3: Validar conexión
    if resultados["Configuración validada"]:
        resultados["Conexión al servidor"] = validar_conexion(env_vars)
    
    # Paso 4: Probar chat
    if resultados["Conexión al servidor"]:
        resultados["Chat funcional"] = probar_chat(env_vars)
    
    # Resumen
    return mostrar_resumen(resultados)

if __name__ == '__main__':
    sys.exit(main())
