# 🚀 Inicio Rápido (5-10 minutos) - Administrador TI

**Para:** Personal técnico que necesita configurar esto YA  
**Tiempo:** 5-10 minutos de setup  
**Requisitos:** Acceso de Administrator en Windows

---

## ⏰ AHORA MISMO (5 minutos)

### Paso 1: Ejecuta el Script de Configuración

```powershell
# Abre PowerShell como Administrator

cd "C:\Users\yuste\Curso LLM\curso-ia-generativa-agentic-llm-rag\docente"

# Ejecuta el script
.\SCRIPT_CONFIGURACION_TAILSCALE.ps1

# Espera a que termine (mostrará ✓ CONFIGURACIÓN COMPLETADA)
```

**¿Qué hace?**
- ✓ Crea 3 grupos de usuarios
- ✓ Crea 3 carpetas compartidas
- ✓ Configura permisos NTFS
- ✓ Habilita Firewall
- ✓ Crea estructura de logs

**Tiempo:** 3 minutos

---

### Paso 2: Instala Tailscale

```
1. Visita: https://tailscale.com/download/windows
2. Descarga e instala (siguiente, siguiente, instalar)
3. Reinicia si te lo solicita
4. Abre Tailscale desde inicio
```

**Tiempo:** 2 minutos

---

## 🌐 EN 10 MINUTOS (Configuración de Tailscale)

### Paso 3: Inicia Sesión en Tailscale

```
1. Tailscale → Click en "Sign in"
2. Se abre navegador automáticamente
3. Inicia sesión con tu cuenta de Tailscale
   (si no tienes, crea una en https://login.tailscale.com)
4. Autoriza la conexión
5. Cierra navegador
```

### Paso 4: Verifica que Tailscale Está Activo

```powershell
# En PowerShell
tailscale status

# Deberías ver algo como:
# 100.123.45.1    Tu-Equipo              [tu-ip-lan] active; idle
# 100.56.78.9     otro-dispositivo       [otra-ip] offline
```

✓ **Si ves "active" = OK**

---

## 🔑 EN 20 MINUTOS (Configurar Acceso)

### Paso 5: Configura las ACL en Tailscale Dashboard

```
1. Abre: https://login.tailscale.com
2. Inicia sesión
3. Haz clic en "Admin console" (arriba a la derecha)
4. Selecciona "Access controls"
5. Copia y pega esta configuración:
```

```json
{
  "acls": [
    {
      "action": "accept",
      "src": ["tag:equipo1", "tag:equipo2", "tag:equipo3"],
      "dst": ["tag:servidor"],
      "ports": ["3389/tcp", "445/tcp", "22/tcp"]
    }
  ],
  "tagOwners": {
    "tag:equipo1": ["owner@domain.com"],
    "tag:equipo2": ["owner@domain.com"],
    "tag:equipo3": ["owner@domain.com"],
    "tag:servidor": ["owner@domain.com"]
  }
}
```

6. Haz clic en "Save ACLs"

---

## 👥 EN 30 MINUTOS (Crear Usuarios)

### Paso 6: Crea Dispositivos/Tags en Tailscale

En el mismo Admin Console:

```
1. Ve a "Machines"
2. Para cada dispositivo/usuario que se vaya a conectar:
   - Haz clic en "..." (más opciones)
   - Selecciona "Edit tags"
   - Añade tag: equipo1, equipo2 o equipo3
   - Guarda

3. También marca este servidor:
   - Añade tag: servidor
```

---

## ✅ VERIFICACIÓN RÁPIDA

**¿Funciona todo?**

```powershell
# 1. Verifica Tailscale
tailscale status
# Resultado: "active"

# 2. Verifica carpetas
Test-Path "C:\EquiposShared\Equipo1"
Test-Path "C:\EquiposShared\Equipo2"
Test-Path "C:\EquiposShared\Equipo3"
# Resultado: True, True, True

# 3. Verifica logs
Test-Path "C:\Logs\Tailscale\registro_accesos.csv"
# Resultado: True

# 4. Verifica Firewall
Get-NetFirewallRule -DisplayName "Tailscale*"
# Resultado: Varias reglas listadas
```

✓ Si todos dan resultado positivo = **LISTO**

---

## 📱 AHORA PRUEBA CON UN USUARIO

### En el laptop/ordenador de un usuario:

```
1. Instala Tailscale (como arriba)
2. Inicia sesión
3. Abre Escritorio Remoto (Windows + R → mstsc)
4. Escribe IP de este servidor en Tailscale:
   tailscale status | busca la línea "100.XXX.XXX.XXX"
5. Conecta
6. Usuario + contraseña (que hayas creado)
7. ¡Listo! Ya está dentro
```

---

## 📋 CHECKLIST PRE-CURSO

```markdown
Día -3:
- [ ] Script SCRIPT_CONFIGURACION_TAILSCALE.ps1 ejecutado
- [ ] Tailscale instalado en servidor
- [ ] Tailscale activo (tailscale status = active)
- [ ] ACL configuradas en dashboard
- [ ] 3 equipos con sus tags

Día -2:
- [ ] Prueba con usuario Equipo1 → conecta OK
- [ ] Prueba con usuario Equipo2 → conecta OK
- [ ] Prueba con usuario Equipo3 → conecta OK
- [ ] Verificar que E1 no puede en franja E2 (horario)
- [ ] Verificar que E2 no puede acceder carpeta E1
- [ ] Logs se crean automáticamente

Día -1:
- [ ] Monitoreo CSV creado
- [ ] Contactos de emergencia documentados
- [ ] Guías enviadas a los equipos
- [ ] Respuesta a dudas completada

Día 0:
- [ ] Tailscale en verde
- [ ] Monitorear primeros 15 minutos
```

---

## 🆘 PROBLEMAS MÁS COMUNES

| Problema | Solución |
|----------|----------|
| "El script no se ejecuta" | Ejecutar PowerShell como Administrator |
| "Tailscale se queda offline" | Reiniciar Tailscale o el servidor |
| "Conexión rechazada" | Revisar ACL y tags en Tailscale dashboard |
| "No puedo acceder a la carpeta" | Verificar permisos NTFS (`icacls`) |
| "Usuario no puede conectar en su hora" | Verificar su tag y ACL |
| "Firewall bloqueando" | Revisar reglas (Get-NetFirewallRule) |

---

## 📞 SOPORTE RÁPIDO

**Tailscale no responde:**
```powershell
# Reiniciar
tailscale down
tailscale up

# O desde GUI: Haz clic en icono Tailscale → "Sign out" → "Sign in"
```

**Problemas de acceso:**
```powershell
# Revisar logs
Get-Content "C:\Logs\Tailscale\eventos_$(Get-Date -Format 'yyyy-MM-dd').log"
```

**Resetear permisos:**
```powershell
# Ejecutar como Administrator
icacls "C:\EquiposShared\Equipo1" /reset /T /C
icacls "C:\EquiposShared\Equipo1" /grant:r "Equipo1_Tailscale:(OI)(CI)M" /C
```

---

## 🎯 RESULTADO FINAL

Después de estos pasos:

```
✓ Servidor Tailscale funcionando
✓ 3 grupos de usuarios creados
✓ 3 carpetas compartidas con permisos correctos
✓ Firewall configurado
✓ Logging automático activo
✓ ACL de seguridad en lugar
✓ Listo para que se conecten los usuarios
```

**Tiempo total:** 10-15 minutos ⏱️

---

## 📚 DOCUMENTOS RELACIONADOS

Después de esto, si necesitas:

| Si quieres... | Consulta |
|---|---|
| Entender el plan completo | RESUMEN_EJECUTIVO.md |
| Leer la política oficial | POLITICA_SEGURIDAD_TAILSCALE.md |
| Enviar a los equipos | GUIA_ACCESO_TAILSCALE_EQUIPOS.md |
| Monitorear accesos | PLANTILLA_MONITOREO_ACCESOS.md |
| Ver horarios | horarios_acceso.json |

---

## ✨ ¡LISTO!

Acabas de configurar acceso seguro mediante Tailscale para 12 usuarios en 15 minutos.

🚀 **El curso puede comenzar.**

---

**Versión:** 1.0 | **Fecha:** Diciembre 2026
