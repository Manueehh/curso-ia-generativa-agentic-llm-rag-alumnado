#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gestor de credenciales del servidor compartido (SOLO PARA DOCENTE)

Permite:
1. Ver todas las claves de los equipos
2. Revocar/cambiar claves si es necesario
3. Monitorear uso por equipo
4. Generar reportes
5. Regenerar .env si se pierden

SEGURIDAD: Este archivo contiene credenciales. Nunca compartir con alumnos.
"""

import json
import os
from pathlib import Path
from datetime import datetime

class Color:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    CYAN = '\033[96m'
    GRAY = '\033[90m'
    BOLD = '\033[1m'
    RESET = '\033[0m'

class GestorCredenciales:
    def __init__(self):
        self.archivo_maestro = Path('docente/configuracion_servidores/configuracion_maestro.json')
        self.configuracion = self.cargar_maestro()
    
    def cargar_maestro(self):
        """Carga archivo maestro de configuración"""
        if not self.archivo_maestro.exists():
            print(f"{Color.RED}✗{Color.RESET} Archivo maestro no encontrado")
            return None
        
        with open(self.archivo_maestro, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def mostrar_credenciales(self):
        """Muestra todas las credenciales (SOLO DOCENTE)"""
        print(f"\n{Color.BOLD}{Color.RED}⚠ CREDENCIALES DEL SERVIDOR (SOLO DOCENTE){Color.RESET}")
        print(f"{Color.GRAY}{'='*70}{Color.RESET}\n")
        
        if not self.configuracion:
            return
        
        for equipo_nombre, equipo_data in self.configuracion.get('equipos', {}).items():
            numero = equipo_data.get('numero')
            clave = equipo_data.get('clave')
            url = equipo_data.get('url')
            modelo = equipo_data.get('modelo_chat')
            
            print(f"{Color.BOLD}Equipo {numero}{Color.RESET}")
            print(f"  URL:    {url}")
            print(f"  Clave:  {Color.YELLOW}{clave}{Color.RESET}")
            print(f"  Modelo: {modelo}")
            print()
    
    def mostrar_instrucciones_equipos(self):
        """Muestra resumen para dar a los jefes de equipo"""
        print(f"\n{Color.BOLD}{Color.GREEN}📋 INSTRUCCIONES PARA JEFES DE EQUIPO{Color.RESET}\n")
        
        instruccion = """
1. DESCARGAR CREDENCIALES
   Ubicación: docente/configuracion_servidores/tu_equipo/
   
2. ARCHIVO .env
   Copia el archivo .env a la raíz de tu proyecto
   
3. GUÍA DE CONEXIÓN
   Lee: GUIA_CONEXION_EQUIPO_X.md
   
4. VALIDAR CONEXIÓN
   python docente/validar_conexion.py
   
5. USAR EN CÓDIGO
   from comun.llm import chat_servidor
   respuesta = chat_servidor("¿Hola?")
        """
        print(instruccion)
    
    def mostrar_estructura_carpetas(self):
        """Muestra estructura de carpetas generada"""
        print(f"\n{Color.BOLD}{Color.CYAN}📁 ESTRUCTURA DE CARPETAS GENERADA{Color.RESET}\n")
        
        estructura = """
docente/
├── configuracion_servidores/
│   ├── configuracion_maestro.json          ← SOLO DOCENTE
│   ├── equipo_1/
│   │   ├── .env                            ← Dar a Equipo 1
│   │   └── GUIA_CONEXION_EQUIPO_1.md      ← Guía personalizada
│   ├── equipo_2/
│   │   ├── .env                            ← Dar a Equipo 2
│   │   └── GUIA_CONEXION_EQUIPO_2.md      ← Guía personalizada
│   └── equipo_3/
│       ├── .env                            ← Dar a Equipo 3
│       └── GUIA_CONEXION_EQUIPO_3.md      ← Guía personalizada
├── validar_conexion.py                     ← Script de test
├── POLITICA_SEGURIDAD_TAILSCALE.md        ← Política completa
└── ...
        """
        print(estructura)
    
    def listar_archivos_equipos(self):
        """Lista archivos preparados para cada equipo"""
        print(f"\n{Color.BOLD}{Color.GREEN}📦 ARCHIVOS LISTOS PARA DISTRIBUIR{Color.RESET}\n")
        
        config_base = Path('docente/configuracion_servidores')
        
        for i in range(1, 4):
            carpeta_equipo = config_base / f'equipo_{i}'
            if carpeta_equipo.exists():
                print(f"Equipo {i}:")
                for archivo in carpeta_equipo.iterdir():
                    tamaño = archivo.stat().st_size
                    print(f"  ✓ {archivo.name} ({tamaño} bytes)")
                print()

def menu_principal():
    """Menú principal del gestor"""
    gestor = GestorCredenciales()
    
    print(f"\n{Color.BOLD}{Color.CYAN}{'='*70}{Color.RESET}")
    print(f"{Color.BOLD}{Color.CYAN}GESTOR DE CREDENCIALES - SERVIDOR COMPARTIDO DEL CURSO{Color.RESET}")
    print(f"{Color.BOLD}{Color.CYAN}{'='*70}{Color.RESET}")
    
    menu_opciones = {
        '1': ('Ver todas las credenciales', gestor.mostrar_credenciales),
        '2': ('Instrucciones para equipos', gestor.mostrar_instrucciones_equipos),
        '3': ('Ver estructura de carpetas', gestor.mostrar_estructura_carpetas),
        '4': ('Listar archivos preparados', gestor.listar_archivos_equipos),
        '0': ('Salir', None)
    }
    
    while True:
        print(f"\n{Color.BOLD}Opciones:{Color.RESET}")
        for key, (desc, _) in menu_opciones.items():
            print(f"  {key}. {desc}")
        
        opcion = input(f"\n{Color.CYAN}Elige una opción: {Color.RESET}").strip()
        
        if opcion in menu_opciones:
            desc, func = menu_opciones[opcion]
            if func is None:
                print(f"\n{Color.GREEN}Saliendo...{Color.RESET}\n")
                break
            func()
        else:
            print(f"{Color.RED}✗ Opción no válida{Color.RESET}")

if __name__ == '__main__':
    menu_principal()
