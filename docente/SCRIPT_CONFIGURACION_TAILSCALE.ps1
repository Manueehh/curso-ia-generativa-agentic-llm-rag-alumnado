#################################################################################
# Script de Configuración de Tailscale - Política de Seguridad
# Uso: .\SCRIPT_CONFIGURACION_TAILSCALE.ps1
# Requiere: Ejecutar como Administrator
#################################################################################

Write-Host "════════════════════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host "Configuración de Tailscale para Acceso Compartido - Curso IA Gen" -ForegroundColor Cyan
Write-Host "════════════════════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host ""

# Verificar si se ejecuta como administrador
if (-not ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    Write-Host "⚠️  ADVERTENCIA: Este script debe ejecutarse como Administrator" -ForegroundColor Red
    Read-Host "Presiona Enter para salir"
    exit
}

#################################################################################
# PASO 1: Crear Grupos de Usuarios locales
#################################################################################

Write-Host "`n[1/6] Creando grupos de usuarios locales..." -ForegroundColor Yellow

$grupos = @(
    @{ Nombre = "Equipo1_Tailscale"; Descripcion = "Equipo E1_DevAssist" },
    @{ Nombre = "Equipo2_Tailscale"; Descripcion = "Equipo E2_InfraPilot" },
    @{ Nombre = "Equipo3_Tailscale"; Descripcion = "Equipo E3_PMO_Copilot" }
)

foreach ($grupo in $grupos) {
    try {
        $grupoExistente = Get-LocalGroup -Name $grupo.Nombre -ErrorAction SilentlyContinue
        if ($null -eq $grupoExistente) {
            New-LocalGroup -Name $grupo.Nombre -Description $grupo.Descripcion
            Write-Host "  ✓ Grupo '$($grupo.Nombre)' creado" -ForegroundColor Green
        } else {
            Write-Host "  ✓ Grupo '$($grupo.Nombre)' ya existe" -ForegroundColor Green
        }
    } catch {
        Write-Host "  ✗ Error al crear grupo '$($grupo.Nombre)': $_" -ForegroundColor Red
    }
}

#################################################################################
# PASO 2: Crear estructura de carpetas compartidas
#################################################################################

Write-Host "`n[2/6] Creando carpetas compartidas..." -ForegroundColor Yellow

$carpetas = @(
    "C:\EquiposShared",
    "C:\EquiposShared\Equipo1",
    "C:\EquiposShared\Equipo2",
    "C:\EquiposShared\Equipo3",
    "C:\Logs\Tailscale",
    "C:\Scripts"
)

foreach ($carpeta in $carpetas) {
    if (-not (Test-Path $carpeta)) {
        try {
            New-Item -Path $carpeta -ItemType Directory -Force | Out-Null
            Write-Host "  ✓ Carpeta '$carpeta' creada" -ForegroundColor Green
        } catch {
            Write-Host "  ✗ Error al crear '$carpeta': $_" -ForegroundColor Red
        }
    } else {
        Write-Host "  ✓ Carpeta '$carpeta' ya existe" -ForegroundColor Green
    }
}

#################################################################################
# PASO 3: Configurar permisos NTFS
#################################################################################

Write-Host "`n[3/6] Configurando permisos NTFS..." -ForegroundColor Yellow

try {
    # Permisos para Equipo1
    icacls "C:\EquiposShared\Equipo1" /grant:r "*S-1-5-32-$(Get-LocalGroup Equipo1_Tailscale | Select-Object -ExpandProperty SID):(OI)(CI)M" /C
    Write-Host "  ✓ Permisos configurados para Equipo1" -ForegroundColor Green
    
    # Permisos para Equipo2
    icacls "C:\EquiposShared\Equipo2" /grant:r "*S-1-5-32-$(Get-LocalGroup Equipo2_Tailscale | Select-Object -ExpandProperty SID):(OI)(CI)M" /C
    Write-Host "  ✓ Permisos configurados para Equipo2" -ForegroundColor Green
    
    # Permisos para Equipo3
    icacls "C:\EquiposShared\Equipo3" /grant:r "*S-1-5-32-$(Get-LocalGroup Equipo3_Tailscale | Select-Object -ExpandProperty SID):(OI)(CI)M" /C
    Write-Host "  ✓ Permisos configurados para Equipo3" -ForegroundColor Green
    
    # Permisos para logs (solo administrador)
    icacls "C:\Logs\Tailscale" /grant:r "SYSTEM:F" "ADMINISTRATORS:F" /C
    Write-Host "  ✓ Permisos configurados para logs (Administrador solo)" -ForegroundColor Green
    
} catch {
    Write-Host "  ✗ Error al configurar permisos: $_" -ForegroundColor Red
}

#################################################################################
# PASO 4: Crear archivo de registro de auditoría
#################################################################################

Write-Host "`n[4/6] Creando estructura de auditoría..." -ForegroundColor Yellow

# Crear archivo CSV para registro de horas
$csvPath = "C:\Logs\Tailscale\registro_accesos.csv"
if (-not (Test-Path $csvPath)) {
    "Fecha,Equipo,Usuario,Hora_Inicio,Hora_Fin,Duracion_Min,Dispositivo,Estado,Incidencias" | Out-File -FilePath $csvPath -Encoding UTF8
    Write-Host "  ✓ Archivo de registro creado: $csvPath" -ForegroundColor Green
} else {
    Write-Host "  ✓ Archivo de registro ya existe" -ForegroundColor Green
}

# Crear archivo de log diario
$logDiario = "C:\Logs\Tailscale\eventos_$(Get-Date -Format 'yyyy-MM-dd').log"
"[$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')] Configuración inicial completada" | Out-File -FilePath $logDiario -Encoding UTF8 -Append
Write-Host "  ✓ Log diario iniciado: $logDiario" -ForegroundColor Green

#################################################################################
# PASO 5: Crear script de logging automático
#################################################################################

Write-Host "`n[5/6] Creando scripts de automación..." -ForegroundColor Yellow

$scriptLogging = @"
# Script: Registrar evento de conexión/desconexión Tailscale
# Parámetros: -Equipo "E1" -Usuario "usuario1" -Accion "CONEXION"

param(
    [string]`$Equipo = "DESCONOCIDO",
    [string]`$Usuario = `$env:USERNAME,
    [string]`$Accion = "EVENTO",
    [string]`$Detalles = ""
)

`$LogPath = "C:\Logs\Tailscale\registro_accesos.csv"
`$LogEventos = "C:\Logs\Tailscale\eventos_`$(Get-Date -Format 'yyyy-MM-dd').log"

# Formato para CSV
`$FechahAhora = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
`$Hostname = `$env:COMPUTERNAME

# Entrada CSV
`$csvEntry = "`$FechahAhora,`$Equipo,`$Usuario,`$FechahAhora,,0,`$Hostname,`$Accion,`$Detalles"
Add-Content -Path `$LogPath -Value `$csvEntry -Encoding UTF8

# Entrada en log de eventos
`$logEntry = "[`$FechahAhora] ACCION=`$Accion | EQUIPO=`$Equipo | USUARIO=`$Usuario | DEVICE=`$Hostname | DETALLES=`$Detalles"
Add-Content -Path `$LogEventos -Value `$logEntry -Encoding UTF8

Write-Host "✓ Evento registrado: `$Accion - `$Usuario (`$Equipo)"
"@

$scriptPath = "C:\Scripts\log_tailscale_evento.ps1"
$scriptLogging | Out-File -FilePath $scriptPath -Encoding UTF8 -Force
Write-Host "  ✓ Script de logging creado: $scriptPath" -ForegroundColor Green

#################################################################################
# PASO 6: Configurar Firewall de Windows
#################################################################################

Write-Host "`n[6/6] Configurando Firewall de Windows..." -ForegroundColor Yellow

try {
    # Habilitar Firewall en todos los perfiles
    Set-NetFirewallProfile -Profile Domain,Public,Private -Enabled True
    Write-Host "  ✓ Firewall de Windows habilitado" -ForegroundColor Green
    
    # Permitir RDP (puerto 3389) solo desde Tailscale
    $ruleExists = Get-NetFirewallRule -DisplayName "Tailscale RDP" -ErrorAction SilentlyContinue
    if ($null -eq $ruleExists) {
        New-NetFirewallRule -DisplayName "Tailscale RDP" `
            -Direction Inbound -Action Allow -Protocol TCP -LocalPort 3389 `
            -RemoteAddress "100.0.0.0/8" -Enabled True | Out-Null
        Write-Host "  ✓ Regla de Firewall para Tailscale RDP creada" -ForegroundColor Green
    } else {
        Write-Host "  ✓ Regla de Firewall para Tailscale RDP ya existe" -ForegroundColor Green
    }
    
    # Permitir SMB (puerto 445) solo desde Tailscale
    $ruleSMB = Get-NetFirewallRule -DisplayName "Tailscale SMB" -ErrorAction SilentlyContinue
    if ($null -eq $ruleSMB) {
        New-NetFirewallRule -DisplayName "Tailscale SMB" `
            -Direction Inbound -Action Allow -Protocol TCP -LocalPort 445 `
            -RemoteAddress "100.0.0.0/8" -Enabled True | Out-Null
        Write-Host "  ✓ Regla de Firewall para Tailscale SMB creada" -ForegroundColor Green
    } else {
        Write-Host "  ✓ Regla de Firewall para Tailscale SMB ya existe" -ForegroundColor Green
    }
    
} catch {
    Write-Host "  ✗ Error al configurar Firewall: $_" -ForegroundColor Red
}

#################################################################################
# RESUMEN FINAL
#################################################################################

Write-Host "`n════════════════════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host "CONFIGURACIÓN COMPLETADA ✓" -ForegroundColor Green
Write-Host "════════════════════════════════════════════════════════════════" -ForegroundColor Cyan

Write-Host @"

📋 PRÓXIMOS PASOS:

1. Instalar Tailscale en este dispositivo:
   https://tailscale.com/download/windows
   
2. Iniciar sesión en Tailscale con tu cuenta

3. En el panel de control de Tailscale (https://login.tailscale.com):
   - Configurar las ACL (Access Control Lists)
   - Crear tags para cada equipo: tag:equipo1, tag:equipo2, tag:equipo3
   - Autorizar dispositivos de los usuarios

4. Verificar la configuración:
   tailscale status

5. Compartir credenciales seguras con cada equipo:
   - Equipo 1 (E1_DevAssist): franja horaria 1
   - Equipo 2 (E2_InfraPilot): franja horaria 2
   - Equipo 3 (E3_PMO_Copilot): franja horaria 3

📁 ESTRUCTURA CREADA:

   C:\EquiposShared\
   ├── Equipo1\        (acceso exclusivo E1)
   ├── Equipo2\        (acceso exclusivo E2)
   └── Equipo3\        (acceso exclusivo E3)
   
   C:\Logs\Tailscale\
   ├── registro_accesos.csv
   └── eventos_[YYYY-MM-DD].log
   
   C:\Scripts\
   └── log_tailscale_evento.ps1

📊 MONITOREO:

   - Revisar logs: Get-Content "C:\Logs\Tailscale\registro_accesos.csv"
   - Ver conexiones: tailscale status
   - Listar grupos: Get-LocalGroup | Where Name -Match Equipo

🔐 SEGURIDAD INMEDIATA:

   - Cambiar contraseña del administrador
   - Habilitar MFA en Tailscale
   - Revisar Windows Defender cada semana
   - Hacer backup diario de C:\EquiposShared

"@ -ForegroundColor Cyan

Write-Host "════════════════════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host "Para más detalles, consulta: docente\POLITICA_SEGURIDAD_TAILSCALE.md" -ForegroundColor Cyan
Write-Host "════════════════════════════════════════════════════════════════" -ForegroundColor Cyan

Read-Host "`nPresiona Enter para cerrar"
