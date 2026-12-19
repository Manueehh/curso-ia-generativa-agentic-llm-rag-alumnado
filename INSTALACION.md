# Instalación del entorno del curso

Esta guía deja tu portátil listo para todo el curso. La haremos juntos en la primera sesión (ejercicio 0). Sigue los pasos en orden y no pases al siguiente hasta que el anterior funcione.

Al terminar tendrás un modelo de lenguaje funcionando **en tu portátil**, sin enviar datos a ningún servicio externo, y el repositorio del curso listo para programar contra él.

| Necesitas | Cuánto |
| --- | --- |
| Memoria RAM | 16 GB |
| Disco libre | 40 GB |
| Permisos | Instalar programas en el portátil |
| Tiempo | Unos 45 minutos, la mayor parte en descargas |

Los comandos están pensados para **Windows con PowerShell**. Cuando cambian en macOS o Linux, se indica debajo.

> **¿Tienes la USB del curso?** Si la red va lenta, el docente pasará una memoria USB con los programas, los modelos y las bibliotecas. Con ella no descargas nada: sigue el apartado [Instalación desde la USB del curso](#usb), que sustituye los pasos 1 a 4.

## Paso 1. Instala los programas

Instala estos cinco programas con las opciones por defecto:

| Programa | Para qué | Dónde |
| --- | --- | --- |
| Python 3.12 | Lenguaje de los laboratorios | [python.org/downloads](https://www.python.org/downloads/) |
| Git | Descargar el repositorio y entregar las prácticas | [git-scm.com](https://git-scm.com/) |
| Visual Studio Code | Editor | [code.visualstudio.com](https://code.visualstudio.com/) |
| Ollama | Motor que descarga y ejecuta los modelos | [ollama.com/download](https://ollama.com/download) |
| LM Studio | Interfaz gráfica para explorar modelos | [lmstudio.ai](https://lmstudio.ai/) |

Tres detalles importantes:

- **Python:** en Windows marca la casilla **«Add python.exe to PATH»** en la primera pantalla del instalador. Instala la versión **3.12**. Otras versiones pueden funcionar, pero el curso está probado con esta.
- **Visual Studio Code:** al abrirlo, instala la extensión **Python** (de Microsoft) desde el panel de extensiones.
- **Ollama:** tras instalarlo queda funcionando en segundo plano. En Windows verás su icono junto al reloj.

Cierra y vuelve a abrir la terminal para que reconozca los programas nuevos. Comprueba que están todos:

```powershell
py -3.12 --version
git --version
ollama --version
```

> En macOS o Linux: `python3.12 --version` en lugar de `py -3.12 --version`.

## Paso 2. Descarga los modelos

Los dos modelos que usaremos todo el curso ocupan unos 2,7 GB:

```powershell
ollama pull granite4:micro
ollama pull embeddinggemma
```

- `granite4:micro` es el modelo de chat: rápido en 16 GB y capaz de usar herramientas y responder en JSON.
- `embeddinggemma` convierte textos en vectores, la base del RAG a partir de la sesión 5.

Pruébalo:

```powershell
ollama run granite4:micro "Hola, ¿quién eres?"
```

Si responde, el modelo ya funciona en tu portátil. Si la red va lenta, avisa al docente: hay una copia de los modelos en una memoria USB.

## Paso 3. Descarga el repositorio

> **Importante:** guarda el curso en una carpeta **fuera de OneDrive, Dropbox o Google Drive**. Esos servicios sincronizan miles de ficheros del entorno de Python y bloquean las bases de datos de la sesión 6. Usa, por ejemplo, `C:\cursos`.

```powershell
mkdir C:\cursos
cd C:\cursos
git clone https://github.com/yustech/curso-ia-generativa-agentic-llm-rag-alumnado.git
cd curso-ia-generativa-agentic-llm-rag-alumnado
```

> En macOS o Linux: `mkdir -p ~/cursos && cd ~/cursos` y después las dos últimas líneas.

## Paso 4. Crea el entorno virtual e instala las dependencias

El entorno virtual es una copia de Python solo para este curso. Así las bibliotecas del curso no interfieren con las de otros proyectos.

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
```

> En macOS o Linux: `python3.12 -m venv .venv` y después `source .venv/bin/activate`.

Si PowerShell responde con un error sobre la **directiva de ejecución**, ejecuta esto una vez y vuelve a activar el entorno:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

Sabrás que el entorno está activo porque la línea de la terminal empieza por `(.venv)`. Con el entorno activo, instala las bibliotecas del curso. Tarda unos minutos:

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Paso 5. Crea tu configuración

El fichero `.env` indica a qué motor y a qué modelos se conecta tu código. Créalo a partir del ejemplo:

```powershell
Copy-Item .env.example .env
```

> En macOS o Linux: `cp .env.example .env`

No hace falta cambiar nada: por defecto apunta a Ollama en tu portátil. El `.env` no se sube a Git, así que más adelante podrás poner en él tus claves sin riesgo.

## Paso 6. Comprueba que todo funciona

```powershell
python comprobar_entorno.py
```

Todas las líneas deben terminar en `OK`. Un `AVISO` no impide empezar; un `ERROR` sí, y debajo de cada uno aparece cómo resolverlo. El resultado correcto termina así:

```text
[OK   ] Chat responde en 4.6 s: «Listo»
[OK   ] Embeddings funcionan (dimensión 768)

Resultado: 0 errores, 0 avisos.
Entorno listo para el curso.
```

**Haz una captura de pantalla de este resultado:** forma parte del entregable de la sesión 1.

## Paso 7. Ejecuta tus primeros ejemplos

```powershell
python sesion_01_introduccion_ia/ejemplos/01_hola_llm.py
python sesion_01_introduccion_ia/ejemplos/02_tres_paradigmas.py
```

El primero hace una pregunta al modelo y muestra cuánto ha tardado y cuántos tokens ha usado. El segundo resuelve el mismo problema con reglas, con machine learning y con un LLM. Lo comentaremos en clase.

## Paso 8. Prepara Visual Studio Code

1. Abre la carpeta del repositorio: **Archivo > Abrir carpeta** y elige `C:\cursos\curso-ia-generativa-agentic-llm-rag-alumnado`.
2. Pulsa `Ctrl+Mayús+P`, escribe **Python: Select Interpreter** y elige el que contiene `.venv`.
3. Abre una terminal nueva (**Terminal > Nuevo terminal**). Debe empezar por `(.venv)`.

Desde ahora puedes trabajar siempre desde la terminal de Visual Studio Code.

## Paso 9. LM Studio (opcional hoy, lo usaremos en la sesión 2)

1. Abre LM Studio, busca `granite-4.0-micro` y descarga la versión en formato **GGUF**.
2. Carga el modelo y hazle la misma pregunta que en el paso 2.
3. Anota en qué se diferencian la experiencia y la velocidad respecto a Ollama.

No tengas modelos cargados a la vez en Ollama y LM Studio: comparten la memoria del portátil.

<a id="usb"></a>

## Instalación desde la USB del curso

La USB sustituye las descargas de los **pasos 1 a 4**. Sirve para **Windows de 64 bits**; si usas macOS o Linux, sigue los pasos normales con Internet.

| En la USB | Qué es |
| --- | --- |
| `instaladores\` | Los cinco programas del paso 1, numerados en el orden de instalación |
| `ollama\models\` | Los modelos `granite4:micro` y `embeddinggemma` |
| `instalar_modelos.ps1` | Script que copia los modelos a tu Ollama |
| `paquetes\` | Las bibliotecas de Python del curso |
| `repositorio\` | Una copia del repositorio del curso |
| `LEEME.txt` | Este mismo resumen |

En los comandos, cambia `D:` por la letra que tenga la USB en tu portátil (la ves en el Explorador de archivos).

**1. Programas.** Ejecuta con doble clic, en orden, los instaladores de `D:\instaladores` y sigue las indicaciones del paso 1 (en Python, marca «Add python.exe to PATH»). `5_lmstudio` es opcional hoy. Al terminar, cierra la terminal y abre una nueva.

**2. Modelos.** En lugar de `ollama pull`:

```powershell
powershell -ExecutionPolicy Bypass -File D:\instalar_modelos.ps1
```

Al final debe listar `granite4:micro` y `embeddinggemma`. No hace falta cerrar Ollama antes.

**3. Repositorio.** Si GitHub funciona, usa el comando del paso 3. Si no, clónalo desde la USB:

```powershell
mkdir C:\cursos
cd C:\cursos
git clone D:\repositorio\curso-alumnado.bundle curso-ia-generativa-agentic-llm-rag-alumnado
cd curso-ia-generativa-agentic-llm-rag-alumnado
git remote set-url origin https://github.com/yustech/curso-ia-generativa-agentic-llm-rag-alumnado.git
git pull
```

La línea `git remote set-url` hace que `git pull` traiga desde GitHub los materiales de los próximos días. Si el último `git pull` falla por la red, no pasa nada: hazlo más tarde.

**4. Entorno virtual y bibliotecas.** En lugar de `pip install -r requirements.txt`:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --no-index --find-links D:\paquetes --upgrade pip
pip install --no-index --find-links D:\paquetes -r requirements.txt
```

Desde aquí, sigue la guía con normalidad a partir del **paso 5**. Cuando termines, pasa la USB a la siguiente persona.

## Si algo falla

| Síntoma | Causa probable | Solución |
| --- | --- | --- |
| `py` o `python` no se reconoce | Python no está en el PATH o la terminal es anterior a la instalación | Cierra y abre la terminal. Si sigue, reinstala Python marcando «Add python.exe to PATH» |
| Se abre la Microsoft Store al escribir `python` | Alias de Windows | Usa `py -3.12`, o desactiva el alias en *Configuración > Aplicaciones > Alias de ejecución* |
| Error de directiva de ejecución al activar `.venv` | PowerShell bloquea scripts | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` |
| `ModuleNotFoundError: No module named 'openai'` | El entorno virtual no está activo | `.venv\Scripts\Activate.ps1` y vuelve a ejecutar |
| `pip install` falla con errores de red o de certificado | Proxy de la red corporativa | Avisa al docente; prueba desde otra red o con la configuración de proxy de la consultora |
| No conecta con `localhost:11434` | Ollama no está arrancado | Abre la aplicación Ollama o ejecuta `ollama serve` |
| `model "granite4:micro" not found` | Falta el modelo | `ollama pull granite4:micro` |
| Respuestas de más de 30 segundos | Poca memoria libre | Cierra aplicaciones y no tengas modelos cargados en LM Studio a la vez |
| Errores raros de ficheros bloqueados o de base de datos | El repositorio está dentro de OneDrive | Clónalo de nuevo en `C:\cursos` (paso 3) |
| No tienes permisos para instalar | Portátil gestionado | Avisa al docente: puedes trabajar contra el servidor compartido, solo necesitas Python y Tailscale |

## Cada día de curso

Al empezar cada sesión:

```powershell
cd C:\cursos\curso-ia-generativa-agentic-llm-rag-alumnado
.venv\Scripts\Activate.ps1
git pull
```

- Comprueba que Ollama está funcionando (su icono junto al reloj).
- `git pull` trae los materiales de la sesión. Si trabajas en un *fork* o en tu propia rama, si `git pull` se queja de tus cambios locales o si da conflictos, usa estas órdenes. Sirven en cualquier rama y **conservan tus ejercicios**: donde tú y el profesor habéis cambiado lo mismo, se queda tu versión.

```powershell
git add -A
git commit -m "Mi trabajo"
git branch -f antes-de-actualizar
git pull --no-rebase --no-edit -X ours https://github.com/yustech/curso-ia-generativa-agentic-llm-rag-alumnado.git main
git checkout antes-de-actualizar -- "sesion_0[1-5]*/ejercicios/*.py"
git commit -m "Conservar mis ejercicios de las sesiones 1 a 5"
```

- Si algún `git commit` responde `nothing to commit`, sigue con la orden siguiente: no había nada que guardar.
- La rama `antes-de-actualizar` es tu copia de seguridad: guarda todo tal como estaba antes de actualizar.
- Si ya estabas a medias de una fusión con conflictos, ejecuta antes `git merge --abort`.
- Para subirlo después a tu *fork*: `git push`.
- Las soluciones del profesor de las sesiones ya trabajadas están en `soluciones_profesor/`, para que las compares con las tuyas.

Si alguna vez tienes dudas sobre tu entorno, vuelve a ejecutar `python comprobar_entorno.py`.

## Servidor compartido

Algunos experimentos usan modelos más grandes en el servidor del curso. No hay claves: el acceso lo controla [Tailscale](https://tailscale.com/download), una red privada.

1. Instala Tailscale e inicia sesión con tu cuenta.
2. Acepta la invitación que te enviará el docente. Es personal: no la reenvíes.
3. Comprueba que Tailscale está conectado y cambia estas dos líneas de tu `.env` con la dirección que te dé el docente:

```ini
LLM_BASE_URL=http://DIRECCION-DEL-SERVIDOR:8080/v1
LLM_API_KEY=ollama
```

`LLM_API_KEY` es solo un relleno: el programa pide un valor, pero el servidor no lo comprueba.

Vuelve a ejecutar `python comprobar_entorno.py` para comprobarlo. Al terminar, deja otra vez la URL de Ollama local (`http://localhost:11434/v1`).
