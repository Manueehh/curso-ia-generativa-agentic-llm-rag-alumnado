# Resumen Ejecutivo - Política de Seguridad Tailscale

**Para:** Administrador / Docente  
**Fecha:** Diciembre 2026  
**Curso:** IA Generativa - 14 sesiones

---

## ✅ ¿Qué he creado?

He preparado una **política completa de seguridad y acceso compartido** mediante Tailscale para los 3 equipos del curso (12 personas totales).

### Documentos Generados

| Archivo | Propósito | Ubicación |
|---------|-----------|-----------|
| **POLITICA_SEGURIDAD_TAILSCALE.md** | Documento oficial de política (12 secciones) | `docente/` |
| **SCRIPT_CONFIGURACION_TAILSCALE.ps1** | Automatiza la configuración inicial (PowerShell) | `docente/` |
| **horarios_acceso.json** | Calendario de accesos en formato JSON (máquina-legible) | `docente/` |
| **GUIA_ACCESO_TAILSCALE_EQUIPOS.md** | Manual para los 3 equipos (instrucciones paso a paso) | `docente/` |
| **PLANTILLA_MONITOREO_ACCESOS.md** | Sistema de auditoría y seguimiento | `docente/` |

---

## 🎯 Características Principales

### 1. **Reparto Equitativo de Tiempos**

```
E1_DevAssist:    21.5 horas  (33.3%)
E2_InfraPilot:   21.5 horas  (33.3%)
E3_PMO_Copilot:  21.0 horas  (33.3%)
─────────────────────────────
TOTAL:          ~64 horas
```

**Distribución:**
- **Sesiones presenciales (3):** Acceso simultáneo para todos ✓
- **Sesiones remotas (11):** Franjas horarias rotativas (3 ó 2.5 horas/equipo/sesión)

### 2. **Autenticación y Seguridad**

```
┌─────────────────────────────────┐
│   Dispositivo Usuario           │
│   (Windows/Mac/Linux)           │
│   ↓ Instala Tailscale           │
│   ↓ Inicia sesión               │
│   ↓ Se conecta a VPN            │
│   ↓ Se autentica (usuario+pass) │
│   ↓ Accede a su carpeta         │
│   ↓ Registra logs               │
└─────────────────────────────────┘
```

**Protecciones:**
- Tailscale VPN (encriptación end-to-end)
- Firewall de Windows (solo puertos 3389, 445, 22)
- Grupos de usuarios NTFS (acceso exclusivo por carpeta)
- MFA obligatorio en Tailscale
- Cambio de contraseña cada 30 días

### 3. **Distribución de Acceso (Horarios)**

| Sesión | Fecha | E1 | E2 | E3 | Notas |
|--------|-------|----|----|----|----|
| 1 | 02/12 | ✓ | ✓ | ✓ | PRESENCIAL - Todos |
| 3 | 04/12 | 09:00-12:30 | 12:30-15:00 | — | REMOTO |
| 4 | 09/12 | 12:00-15:00 | — | 09:00-12:00 | REMOTO |
| 5 | 10/12 | — | 09:00-12:30 | 12:30-15:00 | REMOTO |
| 6 | 11/12 | 09:00-12:30 | 12:30-15:00 | — | REMOTO |
| 7 | 14/12 | ✓ | ✓ | ✓ | PRESENCIAL - Todos |
| 8 | 15/12 | 12:00-15:00 | — | 09:00-12:00 | REMOTO |
| 9 | 16/12 | — | 09:00-12:30 | 12:30-15:00 | REMOTO |
| 10 | 17/12 | 09:00-12:30 | 12:30-15:00 | — | REMOTO |
| 11 | 18/12 | 12:00-15:00 | — | 09:00-12:00 | REMOTO |
| 12 | 21/12 | — | 09:00-12:30 | 12:30-15:00 | REMOTO |
| 14 | 23/12 | ✓ | ✓ | ✓ | PRESENCIAL - Todos |

---

## 🚀 Plan de Implementación

### **PASO 1: Configuración Inicial (1 hora)**

```powershell
# Ejecutar como Administrator en el servidor
cd "C:\Users\yuste\Curso LLM\curso-ia-generativa-agentic-llm-rag\docente"
.\SCRIPT_CONFIGURACION_TAILSCALE.ps1
```

**El script crea automáticamente:**
- ✓ 3 grupos de usuarios locales
- ✓ 3 carpetas compartidas (Equipo1, Equipo2, Equipo3)
- ✓ Estructura de logs y auditoría
- ✓ Reglas de Firewall
- ✓ Script de logging automático

### **PASO 2: Configurar Tailscale (30 min)**

1. Descargar e instalar Tailscale: https://tailscale.com/download/windows
2. Iniciar sesión con tu cuenta
3. Configurar ACL (Access Control Lists) en https://login.tailscale.com
4. Crear tags: `tag:equipo1`, `tag:equipo2`, `tag:equipo3`
5. Autorizar dispositivos de usuarios

### **PASO 3: Comunicar a Equipos (30 min)**

Enviar a cada equipo:
- 📄 `GUIA_ACCESO_TAILSCALE_EQUIPOS.md`
- 📋 Su horario exacto de acceso
- 🔑 Sus credenciales (usuario + contraseña)
- 📞 Contacto de soporte

### **PASO 4: Monitoreo (Continuo)**

Usar `PLANTILLA_MONITOREO_ACCESOS.md` para:
- ✓ Registrar accesos
- ✓ Detectar anomalías
- ✓ Generar reportes semanales
- ✓ Responder a incidentes

---

## 📊 Dashboard de Monitoreo

Crear en Excel una hoja con este contenido:

```
MONITOREO SEMANAL - Semana del 02/12 al 06/12

Equipo | Conexiones | Horas Real | Horas Plan | % Cumplimiento | Incidentes | ✓/✗
-------|------------|-----------|-----------|---|---|----
E1 | 2 | 7.0h | 7.0h | 100% | 0 | ✓
E2 | 2 | 6.9h | 7.0h | 98% | 1* | ⚠
E3 | 2 | 7.1h | 7.0h | 101% | 0 | ✓

*E2: Desconexión inesperada (reconectó OK)
```

---

## 🔐 Procedimientos Críticos

### Si algo falla durante una sesión:

```
┌─────────────────────────────────────┐
│ USUARIO NO PUEDE CONECTAR           │
└─────────────────────────────────────┘
  ↓
¿Estamos en su franja horaria? 
  → SÍ: ir a paso 2
  → NO: "Espera a tu hora asignada"
  ↓
¿Tailscale está en verde?
  → SÍ: ir a paso 3
  → NO: "Reinicia Tailscale"
  ↓
¿Puedes hacer ping a IP del servidor?
  → SÍ: Problema de autenticación → Cambiar password
  → NO: Problema de red → Reiniciar todo
```

### Si detectas acceso no autorizado:

```
ACCIÓN INMEDIATA:
1. DESCONECTAR al usuario:  tailscale down [dispositivo]
2. INVESTIGAR logs:         C:\Logs\Tailscale\
3. DOCUMENTAR:              Crear incidente
4. INFORMAR:                Al docente/administrador
5. RESTAURAR:               Desde backup si es necesario
```

---

## 📋 Checklist Pre-Curso (Semana antes del 02/12)

```markdown
# Configuración Tailscale - Checklist

SERVIDOR (Este ordenador):
- [ ] Instalar Tailscale
- [ ] Ejecutar SCRIPT_CONFIGURACION_TAILSCALE.ps1
- [ ] Verificar que Tailscale está en verde (tailscale status)
- [ ] Crear carpetas compartidas
- [ ] Verificar permisos NTFS
- [ ] Habilitar Firewall
- [ ] Configurar ACL en Tailscale dashboard
- [ ] Crear tags (equipo1, equipo2, equipo3)
- [ ] Generar credenciales temporales
- [ ] Hacer primer backup

COMUNICACIÓN:
- [ ] Enviar GUIA_ACCESO_TAILSCALE_EQUIPOS.md a cada equipo
- [ ] Enviar horarios exactos
- [ ] Proporcionar credenciales individuales
- [ ] Responder dudas sobre instalación
- [ ] Hacerun "dry run" con 1-2 usuarios de cada equipo

PRUEBA:
- [ ] Usuario de E1 se conecta en su franja
- [ ] Usuario de E2 se conecta en su franja
- [ ] Usuario de E3 se conecta en su franja
- [ ] Verificar que acceden solo a su carpeta
- [ ] Verificar que no acceden fuera de horario
- [ ] Desconectar y verificar logs

INICIO OFICIAL:
- [ ] Recordatorio 2 días antes
- [ ] Recordatorio 1 hora antes
- [ ] ✓ Curso comienza con acceso funcionando
```

---

## 🎓 Integración con el Curso

### Para los Equipos:

```
SESIÓN 1 (02/12) - PRESENCIAL
  → Todos en clase física, sin Tailscale

SESIÓN 2-14
  → Remotas: Acceso mediante Tailscale en franjas

SESIÓN 3 (04/12)
  → E1: 09:00-12:30 ✓
  → E2: 12:30-15:00 ✓

SESIÓN 4 (09/12)
  → E3: 09:00-12:00 ✓
  → E1: 12:00-15:00 ✓

... (ver POLITICA_SEGURIDAD_TAILSCALE.md secciones 3.1)
```

### Para el Administrador:

```
LUNES: Revisar logs del fin de semana
MIÉRCOLES: Monitoreo durante sesión
VIERNES: Generar reporte semanal
DOMINGO: Backup preventivo
```

---

## 📞 Contactos y Soporte

### Roles Recomendados:

| Rol | Responsabilidad |
|-----|------------------|
| **Administrador/Docente** | Configuración, ACL, incidentes críticos, contraseñas |
| **Soporte Técnico** | Problemas de conectividad, reinstalaciones, logs |
| **Líder de Equipo** | Comunicar a su equipo, coordinar horarios, reportar problemas |

---

## 💾 Backups

**Configuración recomendada:**

```powershell
# Backup diario a las 20:00
# Script: C:\Scripts\backup_tailscale.ps1

$origen = "C:\EquiposShared"
$destino = "C:\Backups\$(Get-Date -Format 'yyyy-MM-dd')"

New-Item -Path $destino -ItemType Directory -Force | Out-Null
Copy-Item -Path "$origen\*" -Destination $destino -Recurse -Force

Write-Host "✓ Backup completado en $destino"

# Comprimir backups antiguos (>7 días)
Get-ChildItem -Path "C:\Backups" -Directory | 
  Where {$_.LastWriteTime -lt (Get-Date).AddDays(-7)} | 
  ForEach {
    Compress-Archive -Path $_.FullName -DestinationPath "$($_.FullName).zip" -Force
    Remove-Item $_.FullName -Recurse -Force
  }
```

---

## 🎯 Métricas de Éxito

**Objetivo:** 100% cumplimiento de política

| Métrica | Target | Medida |
|---------|--------|--------|
| **Disponibilidad del Servidor** | >99% | Uptime Tailscale |
| **Acceso Autorizado** | 100% | Conexiones dentro de franja horaria |
| **Incidentes** | <5 | Total durante todo el curso |
| **Acceso No Autorizado** | 0 | Intentos bloqueados |
| **Tiempo Respuesta Soporte** | <1 hora | Desde reporte hasta solución |
| **Satisfacción Equipos** | >4/5 | Encuesta final de curso |

---

## 📧 Recursos de Apoyo

- **Sitio oficial Tailscale:** https://tailscale.com/
- **Documentación:** https://tailscale.com/kb/
- **Blog de seguridad:** https://tailscale.com/blog/
- **Foro de soporte:** https://www.reddit.com/r/Tailscale/

---

## ⚠️ Notas Importantes

1. **Cambio de contraseña:** Recordar cambiarla cada 30 días (crítico)
2. **MFA en Tailscale:** Obligatorio antes de que se conecten
3. **Backups diarios:** No son opcionales, son requeridos
4. **Logs de auditoría:** Guardar por mínimo 90 días (compliance)
5. **Incidentes:** Documentar TODOS, incluso los menores

---

## 📝 Control de Versiones

| Versión | Fecha | Cambios | Autor |
|---------|-------|---------|-------|
| 1.0 | 02/12/2026 | Creación inicial | Copilot |

**Próxima revisión:** 23/12/2026 (fin del curso)

---

## 🎉 ¿Listo para empezar?

**Próximos pasos:**

1. ✓ Lee `POLITICA_SEGURIDAD_TAILSCALE.md` completamente
2. ✓ Ejecuta `SCRIPT_CONFIGURACION_TAILSCALE.ps1` en tu servidor
3. ✓ Configura ACL en Tailscale (5-10 minutos)
4. ✓ Envía `GUIA_ACCESO_TAILSCALE_EQUIPOS.md` a los equipos
5. ✓ Haz una prueba con un usuario de cada equipo
6. ✓ Documenta cualquier problema encontrado
7. ✓ Inicio oficial del curso con acceso garantizado

---

**¡Tu política de seguridad está lista para usar!** 🚀

Si necesitas ayuda o tienes preguntas, siempre puedes volver a este documento.

**Éxito con el curso. 🎓**
