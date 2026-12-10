# 🔗 GUÍA DE CONEXIÓN AL SERVIDOR COMPARTIDO
## Equipo 3

**Creada el:** 10/12/2026 11:23  
**Para:** Jefe de Equipo 3

---

## 1️⃣ TUS CREDENCIALES DE ACCESO (PRIVADAS)

| Parámetro | Valor |
|-----------|-------|
| **URL del servidor** | \$(@{url=http://servidor-curso:8080/v1; modelo_embeddings=bge-m3; clave=CURSO-EQUIPO-3-F034688BC55B; puerto=8080; modelo_chat=qwen3:14b; numero=3}.url)\ |
| **Tu clave de equipo** | \$(@{url=http://servidor-curso:8080/v1; modelo_embeddings=bge-m3; clave=CURSO-EQUIPO-3-F034688BC55B; puerto=8080; modelo_chat=qwen3:14b; numero=3}.clave)\ |
| **Modelo de chat** | \$(@{url=http://servidor-curso:8080/v1; modelo_embeddings=bge-m3; clave=CURSO-EQUIPO-3-F034688BC55B; puerto=8080; modelo_chat=qwen3:14b; numero=3}.modelo_chat)\ |
| **Modelo de embeddings** | \$(@{url=http://servidor-curso:8080/v1; modelo_embeddings=bge-m3; clave=CURSO-EQUIPO-3-F034688BC55B; puerto=8080; modelo_chat=qwen3:14b; numero=3}.modelo_embeddings)\ |

⚠️ **IMPORTANTE:** 
- Nunca compartas tu clave con otros equipos
- No la publiques en redes sociales ni correos sin encriptar
- Si alguien más conoce tu clave, notifica al docente inmediatamente

---

## 2️⃣ INSTALACIÓN RÁPIDA

### Opción A: Copiar el archivo .env (RECOMENDADO)

1. Ve a la carpeta **\docente/configuracion_servidores/equipo_3/\**
2. Copia el archivo **\.env\**
3. Pégalo en la raíz de tu repositorio del curso:
   \\\
   tu-proyecto/
   ├── .env          ← Aquí va el archivo
   ├── sesion_01/
   ├── sesion_02/
   └── ...
   \\\
4. ¡Listo! Ya está configurado

### Opción B: Configuración manual

Si prefieres hacerlo manualmente, abre o crea un archivo \.env\ en la raíz de tu proyecto y añade:

\\\ini
SERVIDOR_CURSO_URL=http://servidor-curso:8080/v1
SERVIDOR_CURSO_CLAVE=CURSO-EQUIPO-3-F034688BC55B
SERVIDOR_CURSO_MODELO=qwen3:14b
SERVIDOR_CURSO_MODELO_EMBEDDINGS=bge-m3
LLM_TIMEOUT=120
\\\

---

## 3️⃣ VALIDAR LA CONEXIÓN

Ejecuta el script de validación para confirmar que todo funciona:

\\\ash
python docente/validar_conexion.py
\\\

Deberías ver algo como:

\\\
✓ Configuración cargada
✓ Conectando a \$(@{url=http://servidor-curso:8080/v1; modelo_embeddings=bge-m3; clave=CURSO-EQUIPO-3-F034688BC55B; puerto=8080; modelo_chat=qwen3:14b; numero=3}.url)\...
✓ Autenticación exitosa
✓ Modelo disponible: \$(@{url=http://servidor-curso:8080/v1; modelo_embeddings=bge-m3; clave=CURSO-EQUIPO-3-F034688BC55B; puerto=8080; modelo_chat=qwen3:14b; numero=3}.modelo_chat)\
✓ Latencia: 125ms
\\\

---

## 4️⃣ USAR EL SERVIDOR EN TU CÓDIGO

Una vez configurado, el código detecta automáticamente el servidor compartido.

### Chat simple:

\\\python
from comun.llm import chat_servidor

respuesta = chat_servidor("¿Hola, quién eres?")
print(respuesta)
\\\

### Con control de modelo:

\\\python
from comun.llm import chat_servidor

# Usa el modelo del servidor
respuesta = chat_servidor(
    "Explica qué es RAG",
    modelo="qwen3:14b"
)
print(respuesta)
\\\

### Con embeddings (para RAG):

\\\python
from comun.llm import embeddings_servidor

# Generar vectores para búsqueda
vectores = embeddings_servidor([
    "El RAG es una técnica de IA",
    "Los LLMs usan transformers",
    "Los embeddings capturan semántica"
])

print(f"Vectores generados: {len(vectores)}")
\\\

---

## 5️⃣ MONITOREO DE CUOTA Y USO

Tu equipo tiene acceso compartido con límites justos de uso.

**Visualizar tu uso:**
\\\ash
python docente/monitoreo_equipo_3.py
\\\

**Límites por sesión:**
- Chat: máx. 10 llamadas/minuto
- Embeddings: máx. 100 vectores/minuto
- Tokens totales por día: 100,000

---

## 6️⃣ SOLUCIÓN DE PROBLEMAS

### ❌ "Conexión rechazada"

**Verifica:**
1. ¿Está en línea el servidor?
   \\\ash
   ping servidor-curso
   \\\
2. ¿Está correcta la URL en \.env\?
3. ¿Puede tu ordenador alcanzar esa IP/dominio? (firewall, red, etc.)

**Contacta al docente si persiste.**

### ❌ "Invalid API key"

**Tu clave no funciona porque:**
- Fue copiada incorrectamente
- Tiene caracteres extra o espacios
- Fue revocada (docente puede haberlo hecho)

**Solución:**
1. Verifica que tu \.env\ no tiene espacios: \SERVIDOR_CURSO_CLAVE=CURSO-EQUIPO-3-F034688BC55B\
2. Si aún no funciona, pide una nueva clave al docente

### ❌ "Modelo no encontrado"

Probablemente el modelo se configuró mal. Verifica:
\\\ash
# Ver modelos disponibles
python -c "from comun.llm import listar_modelos_servidor; print(listar_modelos_servidor())"
\\\

---

## 7️⃣ CAMBIAR DE MODELO

Si quieres usar otro modelo disponible en el servidor:

1. Contacta al docente para confirmar disponibilidad
2. Actualiza tu \.env\:
   \\\ini
   SERVIDOR_CURSO_MODELO=tu-nuevo-modelo
   \\\
3. Reinicia tu script

---

## 8️⃣ USAR SERVIDOR LOCAL COMO ALTERNATIVA

Si el servidor compartido no está disponible, puedes cambiar a Ollama local:

**En tu \.env\:**
\\\ini
LLM_BASE_URL=http://localhost:11434/v1
LLM_API_KEY=ollama
CHAT_MODEL=granite4:micro
\\\

**Luego ejecuta:**
\\\ash
ollama serve
\\\

---

## 📞 CONTACTO Y SOPORTE

**Docente:** [Email/Teléfono]  
**Repositorio:** https://github.com/yustech/curso-ia-generativa-agentic-llm-rag  
**Documentación:** docente/POLITICA_SEGURIDAD_TAILSCALE.md

**Horas de disponibilidad del servidor:** 24/7 con mantenimiento semanal (sábados 02:00-04:00)

---

## ✅ CHECKLIST DE CONFIGURACIÓN

- [ ] Copié el archivo \.env\ a mi proyecto
- [ ] Ejecuté \alidar_conexion.py\ sin errores
- [ ] Probé una llamada simple con \chat_servidor()\
- [ ] Configuré el monitoreo de uso
- [ ] Leí la guía de horarios (docente/horarios_acceso.json)

¡Listo! 🎉

---

**Versión:** 1.0  
**Última actualización:** 10/12/2026 11:23  
**Estado:** ✓ Producción

