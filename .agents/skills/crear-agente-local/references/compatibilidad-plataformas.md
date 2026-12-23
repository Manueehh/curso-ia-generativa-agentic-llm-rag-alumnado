# Compatibilidad entre plataformas (Claude, GitHub Copilot, Codex y otros)

Este skill sigue el estándar abierto **Agent Skills (`SKILL.md`)**, con *frontmatter* YAML mínimo (`name` + `description`) y revelación progresiva (`references/` + `scripts/`), para funcionar sin cambios en los principales asistentes.

---

## Rutas de descubrimiento por herramienta

| Herramienta | Ruta de proyecto (en el repo) | Ruta global (todos tus repos) | Notas |
| --- | --- | --- | --- |
| **OpenAI Codex** | `.agents/skills/crear-agente-local/` | `~/.agents/skills/crear-agente-local/` | Recorre desde el CWD hasta la raíz del repo. Sigue symlinks. |
| **GitHub Copilot** | `.agents/skills/crear-agente-local/` (también `.github/skills/` o `.claude/skills/`) | `~/.copilot/skills/` o `~/.agents/skills/` | Disponible en modo agente (VS Code, CLI y bots). |
| **Claude Code** | `.claude/skills/crear-agente-local/` (también `.agents/skills/` en versiones actuales) | `~/.claude/skills/crear-agente-local/` | Si tu versión solo lee `.claude/skills/`, copia o enlaza allí la carpeta. |
| **Antigravity** | `.agents/skills/crear-agente-local/` | `~/.gemini/config/skills/` | Descubrimiento jerárquico automático. |
| **Chats web (Claude.ai / ChatGPT / otros sin descubrimiento local)** | — | — | Adjunta `SKILL.md` (y bajo demanda los ficheros de `references/`) o pégalo en un Proyecto / Custom GPT / instrucción de sistema. |

---

## Instalarlo una vez y usarlo en cualquier proyecto nuevo

### Opción A · Copiar a carpeta global (más fiable en Windows)

PowerShell:
```powershell
$origen = "C:\Curso-Python-IA\curso-ia-generativa-agentic-llm-rag-alumnado\.agents\skills\crear-agente-local"

# Codex, GitHub Copilot y estándar abierto
New-Item -ItemType Directory -Force "$HOME\.agents\skills" | Out-Null
Copy-Item -Recurse -Force $origen "$HOME\.agents\skills\crear-agente-local"

# Claude Code
New-Item -ItemType Directory -Force "$HOME\.claude\skills" | Out-Null
Copy-Item -Recurse -Force $origen "$HOME\.claude\skills\crear-agente-local"

# GitHub Copilot CLI (opcional si ya usa ~/.agents/skills)
New-Item -ItemType Directory -Force "$HOME\.copilot\skills" | Out-Null
Copy-Item -Recurse -Force $origen "$HOME\.copilot\skills\crear-agente-local"
```

macOS / Linux:
```bash
ORIGEN="/ruta/al/curso/.agents/skills/crear-agente-local"
mkdir -p ~/.agents/skills ~/.claude/skills
ln -sfn "$ORIGEN" ~/.agents/skills/crear-agente-local
ln -sfn "$ORIGEN" ~/.claude/skills/crear-agente-local
```

### Opción B · Llevarlo dentro de un proyecto concreto

Copia la carpeta `.agents/skills/crear-agente-local/` a la raíz del nuevo repositorio. Si tu equipo usa una versión de Claude Code que solo escanea `.claude/skills/`, crea un enlace simbólico o copia la misma carpeta en `.claude/skills/crear-agente-local/`.

---

## Cómo invocarlo en cualquier IA

Ejemplos de prompt inicial:
- *«Usa el skill `crear-agente-local` para diseñar y montar un agente en local que revise contratos PDF en mi equipo y prepare borradores de observaciones.»*
- *«Aplica `crear-agente-local`: quiero un asistente para mi homelab que consulte mis docs en Markdown y genere comandos Docker revisables antes de ejecutar.»*
- *«Siguiendo `crear-agente-local`, revisa mi proyecto actual y dime qué fases o puertas faltan antes de pasarlo a piloto.»*
