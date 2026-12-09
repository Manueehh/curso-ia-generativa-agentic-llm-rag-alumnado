# Plantilla de Monitoreo de Accesos Tailscale

Este archivo te ayuda a registrar y monitorear el acceso de los equipos.

## Instrucciones

1. Guarda este archivo como: `MONITOREO_ACCESOS_TAILSCALE.csv`
2. Ábrelo en Excel o Google Sheets
3. Registra cada conexión de los equipos
4. Revísalo semanalmente para detectar anomalías

---

## Formato CSV (copia y pega en un archivo .csv)

```csv
Fecha,Hora_Inicio,Hora_Fin,Equipo,Usuario1,Usuario2,Usuario3,Usuario4,Duracion_Min,Dispositivo1,Dispositivo2,Dispositivo3,Dispositivo4,Incidencias,Notas
2026-12-04,09:00,12:30,E1_DevAssist,usuario1,usuario2,usuario3,usuario4,210,Laptop A,Desktop B,Laptop C,Desktop D,,
2026-12-04,12:30,15:00,E2_InfraPilot,usuario5,usuario6,usuario7,usuario8,150,Laptop E,Desktop F,Laptop G,Desktop H,,
2026-12-09,09:00,12:00,E3_PMO_Copilot,usuario9,usuario10,usuario11,usuario12,180,Laptop I,Desktop J,Laptop K,Desktop L,,
2026-12-09,12:00,15:00,E1_DevAssist,usuario1,usuario2,usuario3,usuario4,180,Laptop A,Desktop B,Laptop C,Desktop D,,
2026-12-10,09:00,12:30,E2_InfraPilot,usuario5,usuario6,usuario7,usuario8,210,Laptop E,Desktop F,Laptop G,Desktop H,,
2026-12-10,12:30,15:00,E3_PMO_Copilot,usuario9,usuario10,usuario11,usuario12,150,Laptop I,Desktop J,Laptop K,Desktop L,,
2026-12-11,09:00,12:30,E1_DevAssist,usuario1,usuario2,usuario3,usuario4,210,Laptop A,Desktop B,Laptop C,Desktop D,,
2026-12-11,12:30,15:00,E2_InfraPilot,usuario5,usuario6,usuario7,usuario8,150,Laptop E,Desktop F,Laptop G,Desktop H,,
```

---

## Columnas Explicadas

| Columna | Descripción | Ejemplo |
|---------|-------------|---------|
| **Fecha** | Fecha de la conexión | 2026-12-04 |
| **Hora_Inicio** | Hora de inicio de sesión | 09:00 |
| **Hora_Fin** | Hora de fin de sesión | 12:30 |
| **Equipo** | Nombre del equipo | E1_DevAssist |
| **Usuario1-4** | Nombres de los usuarios conectados | usuario1 |
| **Duracion_Min** | Minutos de sesión | 210 |
| **Dispositivo1-4** | Tipos de dispositivos usados | Laptop A |
| **Incidencias** | Problemas reportados | Conexión caída a las 11:00 |
| **Notas** | Observaciones adicionales | Usuario1 desconectado antes |

---

## Dashboard de Resumen (Mes)

Copia esta tabla en una pestaña "Resumen" de tu Excel:

| Equipo | Horas Acceso Real | Horas Planeadas | % Cumplimiento | Incidencias | Estado |
|--------|------------------|-----------------|-----------------|-------------|--------|
| E1_DevAssist | 21.5 | 21.5 | 100% | 0 | ✓ OK |
| E2_InfraPilot | 20.8 | 21.5 | 96% | 1 | ⚠ |
| E3_PMO_Copilot | 21.0 | 21.0 | 100% | 0 | ✓ OK |
| **TOTAL** | **63.3** | **64** | **98.9%** | **1** | ✓ |

---

## Script para Importar Datos Automáticamente

Puedes usar este script PowerShell para registrar automáticamente:

```powershell
# Script: registrar_acceso_automatico.ps1
# Ejecutar cada hora via Task Scheduler

$LogCSV = "C:\Logs\monitoreo_accesos_tailscale.csv"

# Obtener conexiones activas de Tailscale
$conexiones = tailscale status --json | ConvertFrom-Json

foreach ($peer in $conexiones.Peers) {
    if ($peer.HostName -match "equipo") {
        $registro = @(
            (Get-Date -Format "yyyy-MM-dd"),
            (Get-Date -Format "HH:mm"),
            "",  # hora fin (completar manual)
            $peer.HostName,
            "",  # usuarios
            "",  # duración
            $peer.OS,
            "",  # incidencias
            "Registro automático"
        ) -join ","
        
        Add-Content -Path $LogCSV -Value $registro -Encoding UTF8
    }
}

Write-Host "✓ Registro de accesos completado"
```

---

## Alertas y Anomalías a Vigilar

| Anomalía | Acción | Responsable |
|----------|--------|-------------|
| Equipo conectado fuera de franja horaria | Desconectar inmediatamente | Administrador |
| Más de 4 usuarios del mismo equipo | Aviso, desconectar extras | Administrador |
| Cambios de archivos entre sesiones | Verificar integridad, investigar | Administrador |
| Fallos de conexión >3 veces/día | Contactar al equipo, revisar logs | Administrador |
| Conexiones de dispositivos desconocidos | Bloquear, investigar | Administrador |
| Duración de sesión anormalmente larga | Aviso de recordatorio | Administrador |

---

## Checklist Semanal

```markdown
## Semana del [FECHA] al [FECHA]

Revisar el lunes siguiente a la semana de curso:

- [ ] Descargar registro de accesos de los 7 días
- [ ] Verificar que cada equipo tuvo su franja horaria
- [ ] Comprobar duración total de acceso (mínimo 90% de lo planeado)
- [ ] Revisar incidentes reportados
- [ ] Verifica integridad de backups
- [ ] Comprobar que no hay accesos no autorizados
- [ ] Generar reporte para los equipos
- [ ] Comunicar cualquier anomalía
- [ ] Verificar que contraseñas se cambiaron (si aplica)
- [ ] Actualizar este checklist

**Problemas encontrados:**
- 

**Acciones tomadas:**
- 

**Fecha de revisión:** ___________
**Revisado por:** ___________
```

---

## Reporte Semanal (Enviar a Equipos)

```markdown
# Reporte de Accesos Tailscale - Semana del [FECHA]

## Resumen

| Equipo | Sesiones | Horas Acceso | Incidencias | Estado |
|--------|----------|--------------|-------------|--------|
| E1_DevAssist | 2 | 7.0h | 0 | ✓ OK |
| E2_InfraPilot | 2 | 6.5h | 1 | ⚠ |
| E3_PMO_Copilot | 2 | 6.0h | 0 | ✓ OK |

## Incidentes

- E2: Desconexión inesperada el 04/12 a las 14:00 (duración 15 min)
  → Acción: Se reconectaron correctamente

## Próximas Sesiones Remotas

- 09/12: E3 (09:00-12:00), E1 (12:00-15:00)
- 10/12: E2 (09:00-12:30), E3 (12:30-15:00)

## Recordatorio de Reglas

✓ Respeta tu franja horaria
✓ Desconecta correctamente al terminar
✓ Reporta problemas inmediatamente

¡Gracias por vuestro compromiso con la seguridad!

**Administrador**
```

---

## Integración con Tailscale Dashboard

Puedes extraer datos directamente de Tailscale:

```powershell
# 1. Instalar Tailscale CLI
# 2. Autenticarse
tailscale login

# 3. Ver dispositivos conectados
tailscale status

# 4. Exportar a JSON
tailscale status --json | ConvertTo-Json | Out-File "estado_tailscale.json"

# 5. Parsear datos
$json = Get-Content "estado_tailscale.json" | ConvertFrom-Json
$json.Peers | Select-Object HostName, OS, LastSeen | Export-Csv "conexiones.csv"
```

---

## Almacenamiento de Registros

**Ubicación:** `C:\Logs\Tailscale\`

**Estructura:**
```
C:\Logs\Tailscale\
├── eventos_2026-12-02.log
├── eventos_2026-12-03.log
├── ...
├── registro_accesos.csv
└── backups/
    ├── backup_2026-12-02.zip
    ├── backup_2026-12-03.zip
    └── ...
```

**Retención:** Mínimo 90 días, máximo 180 días
**Backup:** Diario a las 20:00
**Compresión:** Después de 30 días

---

## Privacidad y Cumplimiento

Este archivo de monitoreo contiene:
- ✓ Información de acceso (cuándo, quién, desde dónde)
- ✗ NO contenido de sesiones
- ✗ NO datos personales sensibles
- ✓ Uso exclusivamente para auditoría de seguridad

**Conformidad:**
- PROTECCIÓN DE DATOS: Acceso restringido a administrador
- CUMPLIMIENTO: Revisado mensualmente
- ELIMINACIÓN: Después de 180 días automáticamente

---

**Versión:** 1.0  
**Fecha:** Diciembre 2026  
**Próxima revisión:** Final del curso
