# Política de Seguridad y Acceso Compartido mediante Tailscale

**Documento:** Política de Seguridad del Curso de IA Generativa  
**Fecha:** Diciembre 2026  
**Vigencia:** Curso 2026 (02/12 - 23/12)  
**Versión:** 1.0

---

## 1. Propósito y Alcance

Esta política establece los procedimientos de seguridad y control de acceso para que los **tres equipos del curso** accedan de forma compartida y segura a este ordenador mediante **Tailscale**, garantizando:

- ✅ **Autenticación segura** mediante Tailscale VPN
- ✅ **Distribución equitativa** del tiempo de uso
- ✅ **Auditoría y trazabilidad** de accesos
- ✅ **Protección de datos** e integridad del sistema
- ✅ **Cumplimiento de horarios** sin conflictos

**Equipos participantes:**
- **Equipo 1 (E1_DevAssist):** 4 personas
- **Equipo 2 (E2_InfraPilot):** 4 personas  
- **Equipo 3 (E3_PMO_Copilot):** 4 personas

---

## 2. Configuración de Acceso mediante Tailscale

### 2.1 Instalación y Configuración Inicial

**En el ordenador servidor (host):**

```powershell
# Descargar e instalar Tailscale
# https://tailscale.com/download/windows

# Iniciar sesión
tailscale login

# Configurar como nodo disponible en la red Tailscale
tailscale up --advertise-routes=0.0.0.0/0 --accept-dns=false
```

**Para cada usuario/equipo:**

1. Instalar Tailscale en su dispositivo
2. Iniciar sesión con una cuenta individual o de equipo
3. El administrador (docente) autoriza la conexión en el panel de control de Tailscale

### 2.2 Configuración de Firewalls y Permisos

```powershell
# Crear grupo de usuarios locales para cada equipo
New-LocalGroup -Name "Equipo1_Tailscale" -Description "Equipo E1_DevAssist"
New-LocalGroup -Name "Equipo2_Tailscale" -Description "Equipo E2_InfraPilot"
New-LocalGroup -Name "Equipo3_Tailscale" -Description "Equipo E3_PMO_Copilot"

# Crear carpeta compartida protegida
mkdir "C:\EquiposShared"
icacls "C:\EquiposShared" /grant:r "Equipo1_Tailscale:(OI)(CI)M"
icacls "C:\EquiposShared" /grant:r "Equipo2_Tailscale:(OI)(CI)M"
icacls "C:\EquiposShared" /grant:r "Equipo3_Tailscale:(OI)(CI)M"

# Crear log de auditoría
mkdir "C:\Logs\Tailscale"
icacls "C:\Logs\Tailscale" /grant:r "SYSTEM:F" "ADMINISTRATORS:F"
```

### 2.3 Reglas ACL en Tailscale

Crear archivo `acl.hujson` en el panel de control de Tailscale:

```json
{
  "acls": [
    {
      "action": "accept",
      "src": ["tag:equipo1"],
      "dst": ["tag:servidor"],
      "ports": ["22/tcp", "3389/tcp", "445/tcp"]
    },
    {
      "action": "accept",
      "src": ["tag:equipo2"],
      "dst": ["tag:servidor"],
      "ports": ["22/tcp", "3389/tcp", "445/tcp"]
    },
    {
      "action": "accept",
      "src": ["tag:equipo3"],
      "dst": ["tag:servidor"],
      "ports": ["22/tcp", "3389/tcp", "445/tcp"]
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

---

## 3. Reparto Equitativo de Tiempos de Uso

### 3.1 Calendario de Sesiones y Acceso

El curso consta de **14 sesiones** de 6 horas cada una. Durante las sesiones de **remoto**, se establece el siguiente reparto:

| Sesión | Fecha | Modalidad | Equipo Prioritario | Hora Acceso | Duración |
|--------|-------|-----------|-------------------|-------------|----------|
| 3 | Vie 04/12 | Remoto | E1_DevAssist | 09:00-12:30 | 3h 30min |
| 3 | Vie 04/12 | Remoto | E2_InfraPilot | 12:30-15:00 | 2h 30min |
| 4 | Mié 09/12 | Remoto | E3_PMO_Copilot | 09:00-12:00 | 3h |
| 4 | Mié 09/12 | Remoto | E1_DevAssist | 12:00-15:00 | 3h |
| 5 | Jue 10/12 | Remoto | E2_InfraPilot | 09:00-12:30 | 3h 30min |
| 5 | Jue 10/12 | Remoto | E3_PMO_Copilot | 12:30-15:00 | 2h 30min |
| 6 | Vie 11/12 | Remoto | E1_DevAssist | 09:00-12:30 | 3h 30min |
| 6 | Vie 11/12 | Remoto | E2_InfraPilot | 12:30-15:00 | 2h 30min |
| 8 | Mar 15/12 | Remoto | E3_PMO_Copilot | 09:00-12:00 | 3h |
| 8 | Mar 15/12 | Remoto | E1_DevAssist | 12:00-15:00 | 3h |
| 9 | Mié 16/12 | Remoto | E2_InfraPilot | 09:00-12:30 | 3h 30min |
| 9 | Mié 16/12 | Remoto | E3_PMO_Copilot | 12:30-15:00 | 2h 30min |
| 10 | Jue 17/12 | Remoto | E1_DevAssist | 09:00-12:30 | 3h 30min |
| 10 | Jue 17/12 | Remoto | E2_InfraPilot | 12:30-15:00 | 2h 30min |
| 11 | Vie 18/12 | Remoto | E3_PMO_Copilot | 09:00-12:00 | 3h |
| 11 | Vie 18/12 | Remoto | E1_DevAssist | 12:00-15:00 | 3h |
| 12 | Lun 21/12 | Remoto | E2_InfraPilot | 09:00-12:30 | 3h 30min |
| 12 | Lun 21/12 | Remoto | E3_PMO_Copilot | 12:30-15:00 | 2h 30min |

**Sesiones presenciales (acceso simultáneo no es problema):**
- Sesión 1 (02/12), Sesión 7 (14/12), Sesión 14 (23/12)

### 3.2 Distribución de Horas Totales

Cada equipo tendrá acceso compartido aproximadamente **21 horas** durante las sesiones remotas:

| Equipo | Horas Acceso | % del Total |
|--------|--------------|------------|
| E1_DevAssist | ~21.5h | 33.3% |
| E2_InfraPilot | ~21.5h | 33.3% |
| E3_PMO_Copilot | ~21h | 33.3% |

---

## 4. Control de Acceso y Autenticación

### 4.1 Credenciales y Autenticación Multifactor

**Obligatorio:**
- Cada usuario debe autenticarse mediante su cuenta de Tailscale personal
- Se recomienda activar MFA (Multi-Factor Authentication) en Tailscale
- Cambiar contraseña mensualmente o si hay incidente

### 4.2 Proceso de Conexión

1. **Conexión a Tailscale:**
   ```powershell
   # El usuario se conecta desde su dispositivo
   tailscale up
   # Accede a la IP de Tailscale del servidor: <IP-TAILSCALE-SERVIDOR>
   ```

2. **Autenticación en el servidor:**
   - Windows: Credentials o Windows Defender
   - Linux/Mac: SSH con clave pública
   - Escritorio remoto (RDP) con credentials de la red

3. **Logging de acceso:**
   El servidor registra automáticamente:
   - Hora de conexión/desconexión
   - Usuario conectado
   - Equipo desde el que se conecta
   - Duración de sesión

### 4.3 Revocación de Acceso

**El administrador (docente) puede:**

```powershell
# Listar dispositivos conectados
tailscale status

# Desconectar un dispositivo específico
tailscale down [nombre-dispositivo]

# Limpiar registro de auditoría
Remove-Item "C:\Logs\Tailscale\*" -Force
```

---

## 5. Auditoría y Trazabilidad

### 5.1 Registro de Eventos (Log)

Se generarán logs en:
- `C:\Logs\Tailscale\conexiones_[FECHA].log`
- Event Viewer de Windows (Seguridad)
- Logs de Tailscale en el panel de control

**Script de registro automático:**

```powershell
# PowerShell script: C:\Scripts\log_tailscale_eventos.ps1

param(
    [string]$Usuario = $env:USERNAME,
    [string]$Equipo = $env:COMPUTERNAME,
    [string]$Accion = "CONEXION"
)

$LogPath = "C:\Logs\Tailscale\conexiones_$(Get-Date -Format 'yyyy-MM-dd').log"

$LogEntry = @{
    Timestamp = Get-Date -Format 'yyyy-MM-dd HH:mm:ss'
    Usuario = $Usuario
    Equipo = $Equipo
    Accion = $Accion
    IPLocal = (Get-NetIPAddress -AddressFamily IPv4 -AddressState Preferred | Select-Object -First 1).IPAddress
    TailscaleIP = (tailscale status | Select-String "address:").Line
} | ConvertTo-Json

Add-Content -Path $LogPath -Value $LogEntry
```

### 5.2 Dashboard de Uso

Crear un archivo Excel para monitoreo:

| Fecha | Equipo | Usuario | Hora Inicio | Hora Fin | Duración (min) | Dispositivo | Incidencias |
|-------|--------|--------|------------|----------|----------------|------------|-------------|
| 04/12/2026 | E1 | Usuario1 | 09:05 | 12:28 | 203 | Laptop A | - |
| 04/12/2026 | E1 | Usuario2 | 09:00 | 12:30 | 210 | Desktop | - |

---

## 6. Medidas de Seguridad

### 6.1 Protección del Sistema

**En el servidor:**

```powershell
# Habilitar Firewall de Windows
Set-NetFirewallProfile -Profile Domain,Public,Private -Enabled True

# Permitir solo Tailscale en puertos específicos
New-NetFirewallRule -DisplayName "Tailscale RDP" `
  -Direction Inbound -Action Allow -Protocol TCP -LocalPort 3389 `
  -RemoteAddress (tailscale status | Select-String "Tailscale" | ForEach-Object {$_.Split()[-1]})

# Habilitar actualización automática de Windows
Set-Service -Name WuAuServ -StartupType Automatic
```

### 6.2 Protección de Datos

**Carpetas y Archivos:**
- Datos del curso: `C:\Datos\Curso` (accesible a todos los equipos)
- Datos sensibles: `C:\Datos\Privado` (acceso solo administrador)
- Trabajos de equipos: `C:\EquiposShared\[Equipo1|Equipo2|Equipo3]` (acceso exclusivo por equipo)

**Encriptación:**
```powershell
# Habilitar BitLocker en C:
Enable-BitLocker -MountPoint "C:" -EncryptionMethod Aes256
```

### 6.3 Monitoreo de Integridad

**Verificar cambios en archivos del curso:**

```powershell
# Script: C:\Scripts\verificar_integridad.ps1
$BasePath = "C:\Curso"
$HashFile = "C:\Hashes\integridad.txt"

Get-FileHash -Path "$BasePath\*" -Recurse | 
  Export-Csv -Path $HashFile -Force
```

---

## 7. Procedimientos de Incidentes

### 7.1 Tipos de Incidentes

| Incidente | Prioridad | Acción | Responsable |
|-----------|-----------|--------|-------------|
| Acceso no autorizado detectado | CRÍTICA | Desconectar inmediatamente, investigar logs | Administrador |
| Sesión excedida de tiempo asignado | MEDIA | Aviso, corte gradual, reporte | Administrador |
| Dispositivo perdido/robado | CRÍTICA | Revocar acceso, cambiar credenciales | Administrador + Equipo |
| Modificación no autorizada de archivos | ALTA | Restaurar desde backup, investigar | Administrador |
| Fallo de autenticación (5+ intentos) | MEDIA | Bloquear usuario temporalmente | Administrador |
| Desconexión inesperada | BAJA | Registrar, reintento autorizado | Usuario |

### 7.2 Protocolo de Respuesta

1. **Detección:** Sistema automático + reporte manual
2. **Contención:** Desconectar acceso inmediato si es crítico
3. **Investigación:** Revisar logs, Event Viewer, Tailscale dashboard
4. **Comunicación:** Avisar al docente y al equipo afectado
5. **Resolución:** Restaurar acceso, cambiar credenciales si es necesario
6. **Documentación:** Registrar en bitácora de incidentes

---

## 8. Horarios Permitidos y Restricciones

### 8.1 Horarios de Acceso

**Acceso permitido:**
- **Lunes a viernes:** Según calendario de sesiones (09:00-15:00)
- **Fuera de horario:** Solo con autorización previa del docente
- **Fines de semana:** No permitido

**Restricciones temporales:**
```powershell
# Script para limitar acceso por horarios
# Se ejecuta cada hora via Task Scheduler

$HoraActual = Get-Date -Format "HHmm"
$DiaActual = (Get-Date).DayOfWeek

if ([int]$HoraActual -lt 0900 -or [int]$HoraActual -gt 1700) {
    # Desconectar todas las sesiones Tailscale no autorizadas
    taskkill /IM Tailscale.exe /F
    Write-Host "Acceso fuera de horario - Tailscale desconectado"
}
```

### 8.2 Límites de Concurrencia

**Máximo de conexiones simultáneas:**
- 1 equipo por franja horaria
- 4 usuarios por equipo (máximo)
- Total: 4 usuarios conectados simultáneamente

```powershell
# Monitorear conexiones
Get-NetTCPConnection -State Established | 
  Where-Object {$_.RemoteAddress -match "100.64|100.127"} | 
  Measure-Object
```

---

## 9. Responsabilidades

### 9.1 Del Administrador (Docente)

- ✅ Configurar y mantener Tailscale
- ✅ Autorizar/revocar accesos
- ✅ Monitorear logs y crear reportes
- ✅ Responder a incidentes
- ✅ Cambiar contraseñas regularmente
- ✅ Hacer backups diarios
- ✅ Comunicar cambios a los equipos

### 9.2 De los Equipos/Usuarios

- ✅ Usar credenciales personales
- ✅ No compartir contraseñas
- ✅ Respetar horarios asignados
- ✅ Desconectarse correctamente
- ✅ Reportar incidentes inmediatamente
- ✅ No modificar archivos fuera de su carpeta
- ✅ No instalar software no autorizado

---

## 10. Cumplimiento y Auditoría

### 10.1 Checklist Semanal

```markdown
## Semana del 02/12 al 06/12

- [ ] Revisar logs de Tailscale
- [ ] Verificar integridad de archivos
- [ ] Comprobar backups
- [ ] Actualizar hoja de horas de acceso
- [ ] Revisar incidentes reportados
- [ ] Enviar reporte a equipos
- [ ] Cambiar contraseña (si aplica)
```

### 10.2 Reporte Mensual

**Contenido:**
- Total de horas de acceso por equipo
- Incidentes detectados
- Cambios en seguridad
- Recomendaciones
- Firmas de conformidad

---

## 11. Anexos

### A. Checklist de Configuración Inicial

```powershell
# 1. Instalar Tailscale
# 2. Crear grupos de usuarios
New-LocalGroup -Name "Equipo1_Tailscale"
New-LocalGroup -Name "Equipo2_Tailscale"
New-LocalGroup -Name "Equipo3_Tailscale"

# 3. Crear carpetas compartidas
mkdir C:\EquiposShared\Equipo1
mkdir C:\EquiposShared\Equipo2
mkdir C:\EquiposShared\Equipo3

# 4. Configurar permisos
# (ver sección 2.2)

# 5. Habilitar logging
mkdir C:\Logs\Tailscale

# 6. Configurar Task Scheduler para limpieza de logs
# (una vez a la semana)

# 7. Crear backup automático
# (diarios a las 20:00)
```

### B. Contactos de Emergencia

| Rol | Nombre | Email | Teléfono |
|-----|--------|-------|----------|
| Administrador | Docente | docente@email.com | +34-XXX-XXX-XXX |
| Soporte Técnico | TI | ti@email.com | +34-XXX-XXX-XXX |
| Líder E1 | - | - | - |
| Líder E2 | - | - | - |
| Líder E3 | - | - | - |

### C. Términos y Condiciones

**Al acceder a este servidor mediante Tailscale, aceptas:**

1. Esta política de seguridad en su totalidad
2. El monitoreo y registro de tu actividad
3. Las restricciones de horario y uso
4. Las consecuencias por incumplimiento
5. No acceder a datos ajenos a tu equipo
6. No modificar la configuración del sistema

**Incumplimiento:** Puede resultar en revocación de acceso y consecuencias académicas.

---

## 12. Historial de Cambios

| Versión | Fecha | Cambios | Autor |
|---------|-------|---------|-------|
| 1.0 | 02/12/2026 | Versión inicial | Docente |

---

**Firma de conformidad:**

Yo/Nosotros reconozco/reconocemos haber leído y aceptado esta política de seguridad.

| Equipo | Líder/Representante | Firma | Fecha |
|--------|-------------------|-------|-------|
| E1_DevAssist | | | |
| E2_InfraPilot | | | |
| E3_PMO_Copilot | | | |

**Docente/Administrador:** ______________ Fecha: __________

---

**Documento clasificado:** Interno  
**Próxima revisión:** 23/12/2026
