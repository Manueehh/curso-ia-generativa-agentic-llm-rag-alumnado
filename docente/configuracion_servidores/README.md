# 🖥️ CONFIGURACIÓN DEL SERVIDOR COMPARTIDO DEL CURSO

**Fecha de creación:** 2026-12-10  
**Versión:** 1.0  
**Estado:** ✓ Producción

---

## 📋 ÍNDICE

1. [Para Jefes de Equipo](#para-jefes-de-equipo)
2. [Para el Docente](#para-el-docente)
3. [Arquitectura y Seguridad](#arquitectura-y-seguridad)
4. [Procedimientos](#procedimientos)
5. [Troubleshooting](#troubleshooting)

---

## 👥 PARA JEFES DE EQUIPO

### 🚀 Inicio Rápido (5 minutos)

#### Paso 1: Obtén tus credenciales
Pide al docente la carpeta de tu equipo en:
```
docente/configuracion_servidores/equipo_X/
```

Deberías recibir:
- 📄 `.env` - Archivo de configuración (PRIVADO)
- 📘 `GUIA_CONEXION_EQUIPO_X.md` - Guía personalizada

#### Paso 2: Copia el .env
```bash
# Copia el .env a la raíz de tu proyecto
cp docente/configuracion_servidores/equipo_X/.env .
```

#### Paso 3: Valida la conexión
```bash
python docente/validar_conexion.py
```

Deberías ver:
```
✓ Configuración validada
✓ Conexión al servidor
✓ Chat funcional
```

#### Paso 4: ¡Usa el servidor!
```python
from comun.llm import chat_servidor

respuesta = chat_servidor("¿Hola, quién eres?")
print(respuesta)
```

---

### 📂 Estructura de tu carpeta

```
tu-proyecto/
├── .env                          ← Configuración privada
├── sesion_01/
├── sesion_02/
├── sesion_03/
└── docente/
    ├── validar_conexion.py      ← Usar para validar
    └── configuracion_servidores/
        ├── equipo_1/
        ├── equipo_2/
        └── equipo_3/
```

---

### 🔒 Seguridad: Lo que DEBES saber

| ✅ PERMITIDO | ❌ PROHIBIDO |
|-------------|-----------|
| Guardar `.env` en tu ordenador | Compartir `.env` con otros equipos |
| Usar tu clave en tus scripts | Publicar tu clave en GitHub/Discord |
| Cambiar modelo en `.env` | Cambiar la clave sin autorización |
| Monitorear tu propio uso | Ver credenciales de otros equipos |
| Contactar docente si hay problemas | Intentar hackear otras credenciales |

**Si tu clave se ve comprometida:**
1. ⚠️ Avisa al docente INMEDIATAMENTE
2. No la uses más
3. El docente te generará una nueva

---

### 📊 Horarios de acceso compartido

Según la política Tailscale (docente/POLITICA_SEGURIDAD_TAILSCALE.md):

- **Equipo 1:** Acceso 00:00 - 08:00 (prioridad)
- **Equipo 2:** Acceso 08:00 - 16:00 (prioridad)
- **Equipo 3:** Acceso 16:00 - 24:00 (prioridad)

Acceso fuera de tu horario es limitado pero posible si el servidor no está sobrecargado.

---

### 🆘 ¿No funciona? Ver [Troubleshooting](#troubleshooting)

---

## 👨‍🏫 PARA EL DOCENTE

### 🔑 Gestionar credenciales

Ver todas las claves:
```bash
python docente/gestor_credenciales_docente.py
```

Opciones:
1. Ver todas las credenciales
2. Ver instrucciones para equipos
3. Ver estructura de carpetas
4. Listar archivos preparados

---

### 📦 ¿Qué se ha generado?

```
docente/configuracion_servidores/
├── configuracion_maestro.json              ← ARCHIVO SECRETO (solo docente)
│   └── Contiene todas las claves
│
├── equipo_1/                               ← Para Equipo 1
│   ├── .env                                ← Credenciales privadas
│   └── GUIA_CONEXION_EQUIPO_1.md          ← Guía personalizada
│
├── equipo_2/                               ← Para Equipo 2
│   ├── .env
│   └── GUIA_CONEXION_EQUIPO_2.md
│
└── equipo_3/                               ← Para Equipo 3
    ├── .env
    └── GUIA_CONEXION_EQUIPO_3.md
```

---

### 📋 Entregar a los equipos

Sigue este proceso:

**1. Verifica configuración**
```bash
python docente/gestor_credenciales_docente.py
# Opción 3 para ver estructura
```

**2. Entrega por equipo**
Copia cada carpeta `equipo_X/` a su equipo correspondiente:
```bash
# Para Equipo 1
cp -r docente/configuracion_servidores/equipo_1/* equipo_1/

# Para Equipo 2
cp -r docente/configuracion_servidores/equipo_2/* equipo_2/

# Para Equipo 3
cp -r docente/configuracion_servidores/equipo_3/* equipo_3/
```

**3. Avisa a los jefes**
"Vuestras credenciales están en: `docente/configuracion_servidores/equipo_X/.env`"

---

### 🔄 Si necesitas cambiar/regenerar credenciales

**Escenario 1: Un equipo perdió su `.env`**
```bash
# Vuelve a copiar desde
docente/configuracion_servidores/equipo_X/.env
```

**Escenario 2: Una clave fue comprometida**
```bash
# Edita configuracion_maestro.json y cambia la clave
# Luego regenera el .env
# NOTA: Esto requiere reiniciar el script de generación
```

---

## 🏗️ Arquitectura y Seguridad

### Decisiones de arquitectura

| Aspecto | Decisión | Razón |
|--------|----------|-------|
| **Claves por equipo** | Única clave por equipo | Facilita auditoría y revocación |
| **Formato de clave** | `CURSO-EQUIPO-N-HASH` | Fácil de identificar y recordar |
| **Distribución** | .env + Guía MD | Seguro y portátil |
| **Validación** | Script Python | Automatizado sin dependencias |
| **Control de versiones** | `.gitignore` incluye `.env` | Las credenciales nunca se suben a Git |

---

### Seguridad implementada

✅ **Claves únicas por equipo**
- Si un equipo es comprometido, solo ese equipo es afectado
- El docente puede revocar claves individuales

✅ **Archivo maestro segregado**
- `configuracion_maestro.json` está fuera del repositorio de alumnos
- Solo el docente lo ve

✅ **Control de acceso por horarios**
- Mediante Tailscale + política oficial (POLITICA_SEGURIDAD_TAILSCALE.md)
- Reparto equitativo: 8 horas/equipo

✅ **Sin credenciales en Git**
- `.env` está en `.gitignore`
- Solo `.env.example` como referencia

✅ **Validación automática**
- Script `validar_conexion.py` sin dependencias pesadas
- Fácil de usar para equipos

---

## 📋 Procedimientos

### Procedimiento: Configurar nuevo servidor

1. **Generar claves únicas por equipo**
   ```python
   # Script en este directorio lo hace automáticamente
   ```

2. **Crear archivos .env**
   ```python
   # Generado con valores secretos
   ```

3. **Generar guías personalizadas**
   ```bash
   # Cada equipo recibe su propia guía
   ```

4. **Crear scripts de validación**
   ```bash
   # validar_conexion.py es independiente
   ```

5. **Entregar a equipos**
   - Carpeta equipo_X/ al equipo respectivo
   - Mantener configuracion_maestro.json como docente

---

### Procedimiento: Revocar acceso a un equipo

```bash
# 1. Editar configuracion_maestro.json
# 2. Cambiar la clave del equipo
# 3. Generar nuevo .env
# 4. No distribuir la carpeta anterior
```

---

### Procedimiento: Monitoreo de uso

Ver política de monitoreo:
```bash
cat docente/PLANTILLA_MONITOREO_ACCESOS.md
```

Usar con logs del servidor:
1. Registrar accesos por equipo
2. Verificar respeto de horarios
3. Detectar anomalías

---

## 🆘 Troubleshooting

### Equipo: "Conexión rechazada"

**Verificar:**
1. ¿URL es correcta? (debe ser `http://servidor-curso:8080/v1`)
2. ¿Servidor está en línea? (`ping servidor-curso`)
3. ¿Firewall permite puerto 8080?

**Solución:**
```bash
# Ejecutar validador
python docente/validar_conexion.py

# Ver errores detallados
python -c "from comun.llm import chat_servidor; chat_servidor('test')"
```

---

### Equipo: "Invalid API key"

**Causas:**
- Clave copiada con espacios extra
- Clave expirada/revocada
- Caracteres especiales mal codificados

**Solución:**
1. Verificar `.env` sin espacios: `SERVIDOR_CURSO_CLAVE=CURSO-EQUIPO-X-XXXX`
2. Si persiste, pedir nueva clave al docente
3. Regenerar `.env` limpio

---

### Equipo: "Modelo no encontrado"

**Causas:**
- Nombre del modelo incorrecto
- Modelo no está cargado en servidor

**Solución:**
1. Verificar nombre exacto en `.env`
2. Contactar docente para listar modelos disponibles
3. Cambiar `SERVIDOR_CURSO_MODELO` si es necesario

---

### Equipo: Latencia muy alta

**Causas:**
- Red lenta
- Servidor sobrecargado
- Modelo muy pesado

**Solución:**
1. Comprobar conexión local: `ping 8.8.8.8`
2. Ver hora actual vs horario prioritario (tu equipo debería tener prioridad)
3. Cambiar a modelo más rápido (consultar docente)

---

## 📚 Documentación relacionada

- 📘 [POLITICA_SEGURIDAD_TAILSCALE.md](./POLITICA_SEGURIDAD_TAILSCALE.md) - Política completa
- 📘 [GUIA_ACCESO_TAILSCALE_EQUIPOS.md](./GUIA_ACCESO_TAILSCALE_EQUIPOS.md) - Acceso técnico
- 📘 [PLANTILLA_MONITOREO_ACCESOS.md](./PLANTILLA_MONITOREO_ACCESOS.md) - Auditoría
- 📄 [horarios_acceso.json](./horarios_acceso.json) - Configuración de horarios

---

## 📞 Soporte

**Docente contacto:** [Tu email/teléfono]

**Repositorio:** https://github.com/yustech/curso-ia-generativa-agentic-llm-rag

**Horas de servidor:** 24/7 con mantenimiento semanal (sábados 02:00-04:00)

---

**Versión:** 1.0  
**Última actualización:** 2026-12-10  
**Estado:** ✓ Producción  
**Seguridad:** ✓ Claves privadas por equipo  
**Auditoría:** ✓ Logs centralizados  
