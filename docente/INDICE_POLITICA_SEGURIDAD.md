# 📚 Índice de Documentos - Política de Seguridad Tailscale

**Curso:** IA Generativa 2026  
**Tema:** Acceso Compartido mediante Tailscale  
**Versión:** 1.0 | **Fecha:** Diciembre 2026

---

## 🎯 Comienza por aquí

### **📋 1. RESUMEN_EJECUTIVO.md** ⭐ COMIENZA AQUÍ
- **Para:** Administradores/Docentes que quieren entender el plan completo
- **Duración:** 15 minutos
- **Contenido:**
  - Resumen de qué se ha creado
  - 3 características principales
  - Plan de implementación paso a paso
  - Checklist pre-curso
  - Métricas de éxito
- **Acción:** Leer esto PRIMERO antes de cualquier otra cosa
- **Siguiente paso:** → `POLITICA_SEGURIDAD_TAILSCALE.md`

---

## 📖 Documentos para Administrador

### **🔐 2. POLITICA_SEGURIDAD_TAILSCALE.md** (Documento Oficial)
- **Para:** Administradores, equipo de IT, auditores
- **Duración:** 45 minutos (lectura completa)
- **Contenido (12 secciones):**
  1. Propósito y alcance
  2. Configuración técnica de Tailscale
  3. Reparto equitativo de tiempos (calendario)
  4. Control de acceso y autenticación
  5. Auditoría y trazabilidad (logs)
  6. Medidas de seguridad
  7. Procedimientos de incidentes
  8. Horarios y restricciones
  9. Responsabilidades
  10. Cumplimiento y auditoría
  11. Anexos técnicos
  12. Términos y condiciones
- **Uso:** Referencia oficial, firma de conformidad
- **Siguiente paso:** → `SCRIPT_CONFIGURACION_TAILSCALE.ps1`

### **⚙️ 3. SCRIPT_CONFIGURACION_TAILSCALE.ps1** (Automatización)
- **Para:** Administradores técnicos (Windows PowerShell)
- **Duración:** 5 minutos de ejecución
- **Contenido (6 pasos automáticos):**
  1. Crear grupos de usuarios locales
  2. Crear carpetas compartidas
  3. Configurar permisos NTFS
  4. Crear estructura de auditoría
  5. Crear script de logging automático
  6. Configurar Firewall de Windows
- **Requisitos:**
  - Ejecutar como Administrator
  - Windows 10+ o Windows Server
  - Tailscale NO instalado aún (lo habrá manualmente)
- **Uso:** Automatiza el 80% de la configuración inicial
- **Comando:**
  ```powershell
  cd "docente"
  .\SCRIPT_CONFIGURACION_TAILSCALE.ps1
  ```
- **Siguiente paso:** → Configurar ACL en Tailscale dashboard

### **📋 4. horarios_acceso.json** (Configuración Legible por Máquinas)
- **Para:** Integraciones automatizadas, dashboards, sincronización
- **Duración:** 2 minutos (consulta)
- **Contenido:**
  - Datos de los 3 equipos
  - Horarios de cada sesión remota
  - Sesiones presenciales
  - Resumen de horas totales
  - Medidas de seguridad en JSON
  - Contactos de emergencia
  - Tipos de incidentes
- **Formato:** JSON válido (compatible con Python, Node.js, etc.)
- **Uso:** 
  - Importar en sistemas de auditoría
  - Validar accesos programáticamente
  - Generar reportes automáticos
- **Ejemplo de uso (Python):**
  ```python
  import json
  with open('horarios_acceso.json') as f:
      config = json.load(f)
  print(config['politica_seguridad']['equipos'][0]['nombre'])
  ```

### **📊 5. PLANTILLA_MONITOREO_ACCESOS.md** (Sistema de Auditoría)
- **Para:** Administradores que registran accesos semanales
- **Duración:** 20 minutos (configuración inicial) + 5 min/semana
- **Contenido:**
  - Instrucciones de uso
  - Formato CSV para Excel
  - Dashboard de resumen mensual
  - Script PowerShell para importar datos automáticamente
  - Alertas y anomalías a vigilar
  - Checklist semanal
  - Reporte semanal (plantilla)
  - Integración con Tailscale CLI
  - Almacenamiento de registros
  - Privacidad y cumplimiento
- **Uso:**
  1. Crear archivo `MONITOREO_ACCESOS_TAILSCALE.csv`
  2. Registrar accesos después de cada sesión remota
  3. Generar reportes semanales
  4. Detectar anomalías
- **Resultado:** Log completo de quién accedió, cuándo y de dónde

---

## 👥 Documentos para Equipos/Usuarios

### **📱 6. GUIA_ACCESO_TAILSCALE_EQUIPOS.md** (Manual de Usuarios)
- **Para:** Los 3 equipos del curso (12 personas)
- **Duración:** 20 minutos (lectura) + 10 min (configuración)
- **Contenido (5 pasos principales):**
  1. ¿Qué necesitas para conectarte?
  2. Paso 1: Instalar Tailscale (Windows/Mac/Linux)
  3. Paso 2: Iniciar sesión en Tailscale
  4. Paso 3: Conoce tu horario de acceso
  5. Paso 4: Conectar al servidor remoto (RDP/SSH/SMB)
  6. Paso 5: Verificar que estás conectado
- **Contenido adicional:**
  - 2 listas (permitido/no permitido)
  - Mejores prácticas de seguridad
  - Solución de problemas (FAQ)
  - Contactos de soporte
  - Checklist pre-conexión
  - Firma de conformidad
- **Uso:** Enviar a cada equipo (versión impresa o digital)
- **Resultado:** Usuario conectado y funcionando en 15 minutos

---

## 🗂️ Estructura de Archivos Recomendada

```
docente/
│
├── 📄 RESUMEN_EJECUTIVO.md              ⭐ COMIENZA AQUÍ
│
├── 📋 POLITICA_SEGURIDAD_TAILSCALE.md   (Documento oficial)
│   └── Firma de conformidad (imprimir)
│
├── ⚙️ SCRIPT_CONFIGURACION_TAILSCALE.ps1 (Ejecutar en servidor)
│
├── 📱 GUIA_ACCESO_TAILSCALE_EQUIPOS.md   (Enviar a equipos)
│   └── Firma de conformidad (cada equipo)
│
├── 📊 PLANTILLA_MONITOREO_ACCESOS.md    (Usar semanalmente)
│   └── MONITOREO_ACCESOS_TAILSCALE.csv (crear en Excel)
│
└── horarios_acceso.json                 (Integración automática)
```

---

## 🚀 Flujo de Implementación (Resumen Rápido)

### **Semana previa al curso (02/12)**

```
Día -7: Leer RESUMEN_EJECUTIVO.md (15 min)
         ↓
Día -5: Ejecutar SCRIPT_CONFIGURACION_TAILSCALE.ps1 (5 min)
         ↓
Día -4: Configurar ACL en Tailscale dashboard (15 min)
         ↓
Día -3: Enviar GUIA_ACCESO_TAILSCALE_EQUIPOS.md a equipos (10 min)
         ↓
Día -2: Prueba de conectividad con 1 usuario de cada equipo (20 min)
         ↓
Día -1: Preparar PLANTILLA_MONITOREO_ACCESOS.md (10 min)
         ↓
Día 1:  CURSO COMIENZA - Acceso funcionando ✓ (02/12)
```

### **Durante el curso**

```
ANTES de cada sesión remota:
  → Verificar que Tailscale está en verde
  → Confirmar franja horaria correcta
  → Preparar archivo de monitoreo

DURANTE sesión remota:
  → Monitorear conexiones activas
  → Estar atento a problemas
  → Registrar en log de accesos

DESPUÉS de cada sesión remota:
  → Verificar desconexiones correctas
  → Registrar en PLANTILLA_MONITOREO_ACCESOS.md
  → Verificar integridad de logs

SEMANALMENTE:
  → Revisar checklist semanal
  → Generar reporte
  → Comunicar a equipos
  → Revisar incidentes
```

---

## 🔍 Búsqueda Rápida por Tema

### "¿Cómo configuro Tailscale?"
→ `POLITICA_SEGURIDAD_TAILSCALE.md` (Sección 2)

### "¿Cuál es mi horario de acceso?"
→ `horarios_acceso.json` o `GUIA_ACCESO_TAILSCALE_EQUIPOS.md` (Paso 3)

### "¿Cómo instalo Tailscale en mi Mac?"
→ `GUIA_ACCESO_TAILSCALE_EQUIPOS.md` (Paso 1)

### "¿Qué hago si me desconectan?"
→ `GUIA_ACCESO_TAILSCALE_EQUIPOS.md` (Sección Solucionar Problemas)

### "¿Cómo registro los accesos?"
→ `PLANTILLA_MONITOREO_ACCESOS.md`

### "¿Cuál es la política de incidentes?"
→ `POLITICA_SEGURIDAD_TAILSCALE.md` (Sección 7)

### "¿Cómo automatizo la configuración?"
→ `SCRIPT_CONFIGURACION_TAILSCALE.ps1`

### "¿Cuáles son las reglas de seguridad?"
→ `GUIA_ACCESO_TAILSCALE_EQUIPOS.md` (Sección Reglas Importantes)

---

## 📞 Soporte Técnico Rápido

| Problema | Solución | Documento |
|----------|----------|-----------|
| Usuario no puede conectar | Verificar franja horaria + reiniciar Tailscale | GUIA_ACCESO... (Problemas) |
| Falla de autenticación | Cambiar contraseña | GUIA_ACCESO... (Paso 2) |
| "Conexión rechazada" | Verificar ACL en Tailscale | POLITICA_SEGURIDAD... (Sección 2.3) |
| Desconexión inesperada | Registrar en log + reintentar | PLANTILLA_MONITOREO... |
| Acceso no autorizado | DESCONECTAR inmediatamente | POLITICA_SEGURIDAD... (Sección 7) |
| ¿Cómo instalar Tailscale? | Ir a https://tailscale.com/download | GUIA_ACCESO... (Paso 1) |

---

## 📊 Checklist de Implementación

```markdown
## CONFIGURACIÓN INICIAL
- [ ] Leer RESUMEN_EJECUTIVO.md
- [ ] Leer POLITICA_SEGURIDAD_TAILSCALE.md
- [ ] Ejecutar SCRIPT_CONFIGURACION_TAILSCALE.ps1
- [ ] Instalar Tailscale en servidor
- [ ] Configurar ACL en https://login.tailscale.com
- [ ] Crear carpetas compartidas (verificar permisos)
- [ ] Habilitar Firewall
- [ ] Crear archivo de monitoreo CSV

## COMUNICACIÓN
- [ ] Enviar GUIA_ACCESO_TAILSCALE_EQUIPOS.md a equipos
- [ ] Proporcionar credenciales individuales
- [ ] Comunicar horarios exactos
- [ ] Proporcionar contacto de soporte
- [ ] Responder dudas pre-conexión

## PRUEBA PRE-CURSO
- [ ] Usuario E1 se conecta en franja E1
- [ ] Usuario E2 se conecta en franja E2
- [ ] Usuario E3 se conecta en franja E3
- [ ] Verificar que NO pueden acceder en otras franjas
- [ ] Verificar acceso exclusivo a su carpeta
- [ ] Verificar logs se crean correctamente
- [ ] Desconectar y verificar desconexión correcta

## INICIO OFICIAL
- [ ] Recordatorio 2 horas antes
- [ ] Verificar Tailscale en verde
- [ ] Monitorear primeras 10 minutos
- [ ] Estar disponible para soporte
- [ ] Registrar primera sesión en log
```

---

## 🎯 Métricas de Éxito

**Después de terminar todo:**

| Métrica | Objetivo | ¿Lo logré? |
|---------|----------|-----------|
| Configuración completada | 100% | ☐ |
| Documentación enviada a equipos | 100% | ☐ |
| Pruebas pre-curso pasadas | 100% | ☐ |
| Primer día de curso sin problemas | 100% | ☐ |
| Logs de auditoría funcionando | 100% | ☐ |
| Incidentes detectados y reportados | <5 total | ☐ |
| Acceso no autorizado bloqueado | 0 | ☐ |

---

## 📞 ¿Necesitas Ayuda?

| Pregunta | Busca en |
|----------|----------|
| ¿Cómo implemento esto? | RESUMEN_EJECUTIVO.md |
| ¿Cuáles son las reglas de seguridad? | POLITICA_SEGURIDAD_TAILSCALE.md |
| ¿Cómo instalo en mi ordenador? | GUIA_ACCESO_TAILSCALE_EQUIPOS.md |
| ¿Cómo automatizo la configuración? | SCRIPT_CONFIGURACION_TAILSCALE.ps1 |
| ¿Cómo registro accesos? | PLANTILLA_MONITOREO_ACCESOS.md |
| ¿Cuál es mi horario? | horarios_acceso.json |

---

## 📅 Próximos Pasos

**Hoy (02/12):**
- [ ] Terminar de leer este documento
- [ ] Abrir RESUMEN_EJECUTIVO.md
- [ ] Preparar para ejecutar script

**Mañana (03/12):**
- [ ] Ejecutar SCRIPT_CONFIGURACION_TAILSCALE.ps1
- [ ] Configurar ACL en Tailscale
- [ ] Enviar guías a equipos

**En 2 días (04/12):**
- [ ] Pruebas de conectividad
- [ ] Monitoreo de primera sesión remota
- [ ] Documentar problemas encontrados

**En 3 días (05/12):**
- [ ] Generar primer reporte
- [ ] Comunicar estado a equipos
- [ ] Ajustar configuración si es necesario

---

## 🏆 ¡Listo para Empezar!

**Tienes todo lo que necesitas para implementar una política de seguridad profesional.**

```
✓ Documentos de política completos
✓ Scripts de automatización listos
✓ Manuales para usuarios preparados
✓ Sistema de monitoreo configurado
✓ Horarios optimizados
✓ Procedimientos de incidentes documentados
```

**Próximo paso:** Abre `RESUMEN_EJECUTIVO.md` y sigue los pasos. 🚀

---

**Versión:** 1.0  
**Creado:** Diciembre 2026  
**Vigencia:** Curso 2026 (02/12 - 23/12)  
**Contacto:** Administrador del Curso

---

*"La seguridad no es un destino, es un viaje continuo."*  
— Principio de Zero Trust
