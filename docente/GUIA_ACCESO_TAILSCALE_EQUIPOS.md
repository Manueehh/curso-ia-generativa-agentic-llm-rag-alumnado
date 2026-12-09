# Guía de Acceso Tailscale - Equipos del Curso

**Fecha:** Diciembre 2026  
**Vigencia:** Durante todo el curso (02/12 - 23/12)

---

## ¿Qué necesitas para conectarte?

Este documento te explica **cómo acceder al ordenador compartido mediante Tailscale** de forma segura.

---

## 📋 Información General

### Tu Equipo

- **Nombre:** 
- **Líder:** 
- **Miembros:** 4 personas
- **Horas de acceso asignadas:** ~21 horas totales
- **Distribución:** Horarios rotativos según sesión

### Acceso compartido

Todos los miembros de tu equipo comparten **el mismo servidor remoto** mediante Tailscale durante las **franjas horarias asignadas**.

⚠️ **IMPORTANTE:** Solo tu equipo puede acceder en tu franja horaria. Otros equipos no tienen permiso en tus horarios.

---

## 🔧 Paso 1: Instalar Tailscale

### En Windows:

1. Descarga Tailscale: https://tailscale.com/download/windows
2. Ejecuta el instalador
3. Sigue las instrucciones (siguiente, siguiente, instalar)
4. Reinicia tu ordenador (si te lo solicita)

### En Mac:

1. Descarga Tailscale: https://tailscale.com/download/macos
2. Abre el .dmg
3. Arrastra Tailscale a Aplicaciones
4. Abre Tailscale desde Aplicaciones

### En Linux:

```bash
curl -fsSL https://tailscale.com/install.sh | sh
```

---

## 🔑 Paso 2: Iniciar Sesión en Tailscale

### Opción A: Desde la aplicación Tailscale

1. Abre Tailscale (verás un icono en la bandeja del sistema)
2. Haz clic en **"Sign in"** o **"Iniciar sesión"**
3. Se abrirá tu navegador automáticamente
4. Inicia sesión con:
   - **Usuario:** tu_usuario@domain.com (a definir)
   - **Contraseña:** (te la proporcionará el administrador)
5. Autoriza la conexión
6. Cierra la ventana del navegador

### Opción B: Desde terminal (Windows PowerShell)

```powershell
# Iniciar Tailscale en modo interactivo
tailscale up

# Verifica que estés conectado
tailscale status
```

---

## 📅 Paso 3: Conoce tu Horario de Acceso

Revisa la tabla de **horarios asignados a tu equipo**:

### Horarios de Acceso (Sesiones Remotas)

| Sesión | Fecha | Hora Inicio | Hora Fin | Tu Equipo |
|--------|-------|------------|----------|-----------|
| 3 | 04/12/2026 | 09:00 | 15:00 | ⏰ Verifica abajo |
| 4 | 09/12/2026 | 09:00 | 15:00 | ⏰ Verifica abajo |
| 5 | 10/12/2026 | 09:00 | 15:00 | ⏰ Verifica abajo |
| 6 | 11/12/2026 | 09:00 | 15:00 | ⏰ Verifica abajo |
| 8 | 15/12/2026 | 09:00 | 15:00 | ⏰ Verifica abajo |
| 9 | 16/12/2026 | 09:00 | 15:00 | ⏰ Verifica abajo |
| 10 | 17/12/2026 | 09:00 | 15:00 | ⏰ Verifica abajo |
| 11 | 18/12/2026 | 09:00 | 15:00 | ⏰ Verifica abajo |
| 12 | 21/12/2026 | 09:00 | 15:00 | ⏰ Verifica abajo |

**⚠️ SOLO durante tu franja horaria puedes conectarte.**

---

## 🖥️ Paso 4: Conectar al Servidor Remoto

Ahora que Tailscale está iniciado, puedes conectarte al servidor.

### Mediante Escritorio Remoto (RDP) - Windows

1. Abre **Conexión a Escritorio Remoto**:
   - Presiona `Windows + R`
   - Escribe `mstsc`
   - Presiona Enter

2. En la ventana que se abre:
   - **Equipo:** Pregunta al administrador la IP de Tailscale (ej: `100.123.45.67`)
   - Presiona **Conectar**

3. Cuando se te pida autenticación:
   - **Usuario:** `.\[TuNombreUsuario]` o solicita al administrador
   - **Contraseña:** La que te haya dado el administrador
   - Haz clic **Aceptar**

### Mediante SSH - Mac / Linux

```bash
# Reemplaza XXX.XXX.XXX.XXX por la IP de Tailscale del servidor
ssh usuario@100.XXX.XXX.XXX

# Se te pedirá la contraseña
# Escríbela (no verás caracteres, es normal)
# Presiona Enter
```

### Mediante SMB (Compartir Carpetas) - Todos

1. En tu gestor de archivos:
   - Windows: **Mi PC** → **Conectar unidad de red**
   - Mac: **Ir** → **Conectar al servidor**
   - Linux: **Otros lugares** → **Conectar con servidor**

2. Ruta:
   ```
   \\100.XXX.XXX.XXX\EquiposShared\[TuEquipo]
   ```

3. Usuario y contraseña (iguales que para RDP/SSH)

---

## ✅ Paso 5: Verificar que Estás Conectado

Desde PowerShell o terminal, verifica tu conexión:

```powershell
# Windows PowerShell
tailscale status

# Deberías ver algo como:
# 100.123.45.1    mituserpc            192.168.1.100 active; idle 15s ago

# Si aparece "active" ✓ estás conectado
```

---

## 📝 Reglas Importantes (LEE CUIDADOSAMENTE)

### ✅ PERMITIDO:

- ✓ Conectarte durante **tu franja horaria asignada**
- ✓ Usar la carpeta `C:\EquiposShared\[TuEquipo]` para guardar trabajos
- ✓ Acceder a datos públicos del curso en `C:\Datos\Curso`
- ✓ Usar 4 usuarios simultáneamente máximo (tu equipo)
- ✓ Cambiar tu contraseña si la olvidas (pedir al administrador)
- ✓ Reportar problemas de conexión inmediatamente

### ❌ NO PERMITIDO:

- ✗ Conectarte fuera de tu franja horaria
- ✗ Acceder a carpetas de otros equipos
- ✗ Compartir tu contraseña con otros usuarios
- ✗ Intentar piratear o "romper" la seguridad
- ✗ Descargar/instalar software no autorizado
- ✗ Modificar archivos de otros equipos
- ✗ Dejar sesiones abiertas (cerrar siempre)

**Consecuencia de incumplimiento:** Pérdida de acceso y sanciones académicas.

---

## 🔐 Seguridad

### Mejores Prácticas:

1. **Cierra siempre tu sesión:**
   ```powershell
   tailscale down
   ```
   O desconecta desde la GUI de Tailscale.

2. **No compartas tu contraseña** con nadie, ni siquiera con otros miembros de tu equipo.

3. **Si alguien te pide tu contraseña,** avisa al administrador inmediatamente.

4. **Cambios contraseña regularmente** (cada 30 días mínimo).

5. **Cierra el Escritorio Remoto** cuando termines:
   - Presiona `Alt + F4` o cierra la ventana

6. **Si olvidas tu contraseña:**
   - Contacta al administrador
   - Te ayudará a restablecerla

---

## 📊 Tu Carpeta de Trabajo

Cuando estés conectado, tendrás acceso a:

```
C:\EquiposShared\[TuEquipo]\
├── sesion_01/
├── sesion_02/
├── ...
└── proyecto_final/
```

**Esta es tu carpeta compartida con tu equipo.** Guarda aquí todos los trabajos que hagas.

---

## 🆘 Solucionar Problemas

### Problema: "No puedo conectarme"

**Soluciones:**

1. ¿Tailscale está abierto? → Ábrelo desde Inicio
2. ¿Estás en tu franja horaria? → Verifica la tabla arriba
3. ¿Tailscale está conectado? → Mira el icono (verde = conectado)
4. ¿Escribiste bien la IP? → Pregunta al administrador
5. ¿Contraseña correcta? → Intenta 3 veces, luego contacta al admin

### Problema: "Conexión rechazada"

**Soluciones:**

1. Tu equipo puede estar fuera de tu franja horaria → Espera a tu turno
2. El servidor podría estar down → Contacta al administrador
3. Firewall bloqueando → Pide al administrador que revise

### Problema: "Tailscale se cierra solo"

**Soluciones:**

1. Reinicia Tailscale
2. Reinicia tu ordenador
3. Desinstala y reinstala Tailscale
4. Si persiste → contacta al administrador

---

## 📞 Contactos de Soporte

Si algo falla o tienes dudas:

| Rol | Nombre | Email | Teléfono |
|-----|--------|-------|----------|
| **Administrador** | Docente | docente@email.com | +34-XXX-XXX-XXX |
| **Soporte Técnico** | TI | ti@email.com | +34-XXX-XXX-XXX |
| **Tu Líder de Equipo** | *Por definir* | | |

**Tiempo de respuesta esperado:** 1 hora máximo (durante horario de curso)

---

## 📋 Checklist Antes de Conectar

- [ ] Tailscale instalado en mi ordenador
- [ ] He iniciado sesión en Tailscale
- [ ] Conozco mi franja horaria de acceso
- [ ] Tengo la IP del servidor Tailscale
- [ ] Tengo mis credenciales (usuario + contraseña)
- [ ] He leído las reglas de seguridad (arriba)
- [ ] Entiendo que solo mi equipo puede acceder en mi franja

---

## 📚 Aprende Más

- **Documentación oficial de Tailscale:** https://tailscale.com/kb/
- **Troubleshooting de Tailscale:** https://tailscale.com/kb/1023/troubleshooting/
- **Política de Seguridad del Curso:** Pide al administrador

---

**Fecha de elaboración:** Diciembre 2026  
**Versión:** 1.0  
**Próxima actualización:** Final del curso

---

## Firma de Conformidad

Yo, **________________**, confirmo que:

- ✓ He leído esta guía completa
- ✓ Entiendo las reglas de seguridad
- ✓ Respetaré los horarios asignados
- ✓ No compartiré mis credenciales
- ✓ Reportaré problemas al administrador

**Firma:** _________________________ **Fecha:** _____________

**Equipo:** _________________________ **Líder:** _____________

---

¡**¡Bienvenido al curso de IA Generativa!**

Estamos emocionados de trabajar contigo. Si tienes dudas, **no dudes en preguntar**.

🚀 **¡Que lo disfrutes!**
