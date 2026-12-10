# 🗂️ ÍNDICE RÁPIDO DE CONFIGURACIÓN - SERVIDOR COMPARTIDO

**Documento de referencia rápida para acceder a toda la configuración**

---

## 📋 PARA JEFES DE EQUIPO

### 🚀 Inicio Rápido (5 minutos)

| Paso | Acción | Ubicación |
|------|--------|-----------|
| 1️⃣ | Obtener credenciales | `docente/configuracion_servidores/equipo_X/` |
| 2️⃣ | Copiar `.env` | Raíz del proyecto |
| 3️⃣ | Validar conexión | `python docente/validar_conexion.py` |
| 4️⃣ | Usar en código | `from comun.llm import chat_servidor` |

### 📚 Documentación Personal

- **📄 GUIA_CONEXION_EQUIPO_1.md** → Para Equipo 1
- **📄 GUIA_CONEXION_EQUIPO_2.md** → Para Equipo 2
- **📄 GUIA_CONEXION_EQUIPO_3.md** → Para Equipo 3

### 🔑 Tu Configuración

```
docente/configuracion_servidores/equipo_X/
├── .env                        ← Copiar a raíz
└── GUIA_CONEXION_EQUIPO_X.md   ← Tu guía
```

### 🆘 Si hay problemas

1. Ejecuta: `python docente/validar_conexion.py`
2. Lee tu guía personalizada
3. Revisa: `docente/configuracion_servidores/README.md`

---

## 👨‍🏫 PARA EL DOCENTE

### 🔧 Gestión de Credenciales

```bash
python docente/gestor_credenciales_docente.py
```

Opciones:
1. Ver todas las credenciales (claves maestro)
2. Instrucciones para equipos
3. Ver estructura de carpetas
4. Listar archivos preparados

### 📧 Entregar a Equipos

**Opción A: Email directo**
- Ver: `docente/INSTRUCCIONES_ENTREGA_EQUIPOS.md`
- Contiene emails listos para copiar

**Opción B: Copiar carpetas**
```bash
cp -r docente/configuracion_servidores/equipo_1 ./
cp -r docente/configuracion_servidores/equipo_2 ./
cp -r docente/configuracion_servidores/equipo_3 ./
```

**Opción C: Aviso simple**
```
"Vuestras credenciales están en:
docente/configuracion_servidores/equipo_X/"
```

### 📚 Documentación Docente

| Documento | Propósito |
|-----------|-----------|
| `RESUMEN_CONFIGURACION_SERVIDOR.md` | Resumen completo de lo generado |
| `configuracion_servidores/README.md` | Guía maestra de gestión |
| `configuracion_servidores/configuracion_maestro.json` | Archivo con todas las claves |
| `INSTRUCCIONES_ENTREGA_EQUIPOS.md` | Emails listos para los equipos |
| `gestor_credenciales_docente.py` | Herramienta de gestión |

### ⏰ Horarios de Acceso (Tailscale)

```
Equipo 1: 00:00 - 08:00 UTC (Prioridad 8h)
Equipo 2: 08:00 - 16:00 UTC (Prioridad 8h)
Equipo 3: 16:00 - 24:00 UTC (Prioridad 8h)
```

Ver política completa: `docente/POLITICA_SEGURIDAD_TAILSCALE.md`

---

## 🏗️ ESTRUCTURA DEL REPOSITORIO

```
docente/
│
├── 📋 Política de Seguridad (Anterior)
│   ├── POLITICA_SEGURIDAD_TAILSCALE.md
│   ├── GUIA_ACCESO_TAILSCALE_EQUIPOS.md
│   ├── PLANTILLA_MONITOREO_ACCESOS.md
│   ├── RESUMEN_EJECUTIVO.md
│   ├── INDICE_POLITICA_SEGURIDAD.md
│   ├── INICIO_RAPIDO_5MIN.md
│   ├── SCRIPT_CONFIGURACION_TAILSCALE.ps1
│   ├── 00_COMIENZA_AQUI_POLITICA_SEGURIDAD.txt
│   └── horarios_acceso.json
│
├── ✨ Configuración del Servidor (NUEVO)
│   ├── RESUMEN_CONFIGURACION_SERVIDOR.md
│   ├── INSTRUCCIONES_ENTREGA_EQUIPOS.md
│   ├── validar_conexion.py
│   ├── gestor_credenciales_docente.py
│   │
│   └── configuracion_servidores/
│       ├── README.md
│       ├── configuracion_maestro.json
│       │
│       ├── equipo_1/
│       │   ├── .env
│       │   └── GUIA_CONEXION_EQUIPO_1.md
│       │
│       ├── equipo_2/
│       │   ├── .env
│       │   └── GUIA_CONEXION_EQUIPO_2.md
│       │
│       └── equipo_3/
│           ├── .env
│           └── GUIA_CONEXION_EQUIPO_3.md
│
└── 📚 (Otros archivos del repositorio)
```

---

## 🔍 BÚSQUEDA RÁPIDA

**Busco...** → **Voy a...**

| Busco | Archivo |
|-------|---------|
| Cómo configurar mi conexión | `docente/configuracion_servidores/equipo_X/GUIA_CONEXION_EQUIPO_X.md` |
| Validar que funciona | `python docente/validar_conexion.py` |
| Mi archivo .env | `docente/configuracion_servidores/equipo_X/.env` |
| Política de seguridad completa | `docente/POLITICA_SEGURIDAD_TAILSCALE.md` |
| Horarios de acceso | `docente/configuracion_servidores/horarios_acceso.json` |
| Cómo monitorear uso | `docente/PLANTILLA_MONITOREO_ACCESOS.md` |
| Email para equipos | `docente/INSTRUCCIONES_ENTREGA_EQUIPOS.md` |
| Resumen de lo generado | `docente/RESUMEN_CONFIGURACION_SERVIDOR.md` |
| Ver todas las claves | `python docente/gestor_credenciales_docente.py` |
| Guía maestra de gestión | `docente/configuracion_servidores/README.md` |

---

## 🎯 FLUJOS DE TRABAJO

### Flujo 1: Equipo quiere empezar

```
Equipo pide ayuda
       ↓
Lee: GUIA_CONEXION_EQUIPO_X.md
       ↓
Copia .env a su proyecto
       ↓
Ejecuta: python docente/validar_conexion.py
       ↓
Resuelve errores con script
       ↓
¡Listo! Usa: from comun.llm import chat_servidor
```

### Flujo 2: Docente necesita ayuda

```
Pregunta/Problema
       ↓
Ve: docente/configuracion_servidores/README.md
       ↓
O ejecuta: python docente/gestor_credenciales_docente.py
       ↓
Resuelve operación
       ↓
Contacta a equipo si es necesario
```

### Flujo 3: Revisar uso del servidor

```
Ver PLANTILLA_MONITOREO_ACCESOS.md
       ↓
Revisar logs del servidor
       ↓
Verificar respeto de horarios
       ↓
Detectar anomalías
       ↓
Actuar si es necesario
```

---

## ⚡ COMANDOS FRECUENTES

```bash
# Validar conexión (para equipos)
python docente/validar_conexion.py

# Gestionar credenciales (para docente)
python docente/gestor_credenciales_docente.py

# Ver política de seguridad
cat docente/POLITICA_SEGURIDAD_TAILSCALE.md

# Listar archivos de configuración
ls -la docente/configuracion_servidores/

# Ver estructura de carpetas
tree docente/configuracion_servidores/
```

---

## 📞 CONTACTOS

| Rol | Acción | Referencia |
|-----|--------|-----------|
| **Equipo** | No funciona conexión | Ejecuta `validar_conexion.py` |
| **Equipo** | Pregunta sobre uso | Lee `GUIA_CONEXION_EQUIPO_X.md` |
| **Equipo** | Pregunta sobre seguridad | Lee `POLITICA_SEGURIDAD_TAILSCALE.md` |
| **Docente** | Cambiar servidor | Edit `configuracion_maestro.json` |
| **Docente** | Revocar acceso | Edit clave en `configuracion_maestro.json` |
| **Docente** | Ver auditoría | Ve `PLANTILLA_MONITOREO_ACCESOS.md` |

---

## ✅ CHECKLIST DE IMPLEMENTACIÓN

**Para el Docente:**

- [ ] Leí `RESUMEN_CONFIGURACION_SERVIDOR.md`
- [ ] Ejecuté `gestor_credenciales_docente.py` (ver credenciales)
- [ ] Verifiqué que las 3 carpetas `equipo_X/` existen
- [ ] Preparé instrucciones para los equipos (email/copia)
- [ ] Informé a los jefes de equipo sobre disponibilidad

**Para cada Equipo:**

- [ ] Accedí a `docente/configuracion_servidores/equipo_X/`
- [ ] Copié `.env` a la raíz del proyecto
- [ ] Ejecuté `python docente/validar_conexion.py`
- [ ] Vi "✓ TODOS LOS TESTS PASARON"
- [ ] Probé código: `from comun.llm import chat_servidor`

---

## 🎓 NOTAS DIDÁCTICAS

Este sistema implementa:

✅ **Seguridad:** Claves únicas, sin credenciales en Git  
✅ **Escalabilidad:** Fácil agregar/remover equipos  
✅ **Equidad:** Reparto de horarios mediante Tailscale  
✅ **Facilidad:** Setup en 5 minutos, validación automática  
✅ **Auditoría:** Logs centralizados por equipo  

---

**Versión:** 1.0  
**Fecha:** 2026-12-10  
**Estado:** ✓ Producción  

🚀 **¡LISTO PARA USAR!**
