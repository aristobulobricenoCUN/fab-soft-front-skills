# Requisitos del estándar multiagente y cómo instalarlos

Esta guía es para quien recibe la skill sin tener nada instalado. La skill **no instala nada**: comprueba el entorno con `scripts/check_env.py` (o con la revisión manual de abajo) y le muestra al dev qué falta y cómo resolverlo. El dev ejecuta las instalaciones.

Comandos tomados de la documentación oficial de cada herramienta (revisada el 2026-12-05). Si un comando falla, consulta la URL de su fila: puede haber cambiado.

## Orden recomendado

1. Python 3.8+ y Git.
2. Node.js (necesario para `npx`: instalar skills y el servidor de memoria).
3. Herdr core (`hc`).
4. Hermes Agent.
5. Al menos un CLI de agente (Claude Code, OpenCode, Gemini…) con su modelo y su cuenta configurados.
6. Las skills: `ai-team-setup`, `spec-driven-dev` y `memoria`.
7. El servidor MCP de memoria (solo si se va a usar la skill `memoria`).
8. Las plantillas de Herdr por rol.

## 1. Base

| Requisito | Para qué | Cómo |
|---|---|---|
| Python ≥ 3.8 | Scripts de la skill (`check_env.py`, `scaffold.py`, `detect_agents.py`) | Instalador de https://www.python.org/downloads/ (en Windows, marca «Add python.exe to PATH»). Sin Python, la skill funciona en modo manual. |
| Git | Detectar la raíz del repositorio y versionar `.ai-team/` | https://git-scm.com/downloads (Claude Code también lo recomienda en Windows). |
| Node.js | `npx` para instalar skills y lanzar el servidor de memoria (el servidor pide Node ≥ 24; Claude Code por npm, Node ≥ 22) | https://nodejs.org/ |

## 2. Herdr core (`hc`) — obligatorio

Ejecuta a los agentes en terminales que siguen vivas. Fuente: https://herdr.dev/core/

- Windows (PowerShell): `powershell -c "irm https://releases.herdr.dev/core/install.ps1 | iex"`
- macOS / Linux: `curl -fsSL https://releases.herdr.dev/core/install.sh | sh`
- Comprobar: `hc --version` y `hc ls`.

## 3. Hermes Agent — obligatorio (Coordinator)

Fuente: https://hermes-agent.nousresearch.com/docs/getting-started/installation

- Windows (PowerShell): `iex (irm https://hermes-agent.nousresearch.com/install.ps1)`
- macOS / Linux / WSL2: `curl -fsSL https://hermes-agent.nousresearch.com/install.sh | bash`
- Después: `hermes setup` (asistente: proveedor y modelo). Comprobar: `hermes --version` y `hermes doctor`.

## 4. CLI de agentes — al menos uno

| Agente | Instalación | Fuente |
|---|---|---|
| Claude Code | Windows: `irm https://claude.ai/install.ps1 \| iex` · macOS/Linux: `curl -fsSL https://claude.ai/install.sh \| bash` · npm: `npm install -g @anthropic-ai/claude-code@latest` | https://code.claude.com/docs/en/setup |
| OpenCode | Windows: descarga del zip oficial (no hay gestor de paquetes en Windows) · macOS/Linux: `curl -fsSL https://opencode.ai/v2/install \| bash` · npm: `npm install -g @opencode/cli` | https://opencode.ai/docs |
| Gemini CLI | `npm install -g @google/gemini-cli` · macOS/Linux: `brew install gemini-cli`. Nota: el README indica que el acceso individual gratuito pasó a Antigravity CLI (`agy`). | https://github.com/google-gemini/gemini-cli |

Cada CLI necesita su cuenta y su modelo configurados (inicia sesión una vez abriéndolo a mano). Comprobar: `<cli> --version`.

## 5. Skills

Se instalan con el CLI de skills (https://skills.sh/docs/cli): `npx skills add <owner/repo>`.

| Skill | Repositorio |
|---|---|
| `ai-team-setup` | `aristobulobricenoCUN/fab-soft-front-skills` |
| `spec-driven-dev` | `fabricaSoftwareCUN/fab-skills` |
| `memoria` | `fabricaSoftwareCUN/fab-skills` |

Ejemplo: `npx skills add fabricaSoftwareCUN/fab-skills` (elige las skills cuando lo pregunte).

Cada herramienta lee las skills de su propia carpeta. Comprueba que todas las del equipo las vean (`check_env.py` lo informa):

| Herramienta | Carpetas donde busca `check_env.py` |
|---|---|
| Compartidas | `~/.agents/skills` |
| Claude Code | `~/.claude/skills`, `<repo>/.claude/skills` |
| Hermes | `%LOCALAPPDATA%\hermes\skills` (Windows) o `~/.hermes/skills`; listar con `hermes skills list` |
| OpenCode | `~/.config/opencode/skill(s)`, `<repo>/.opencode/skill(s)` |

Si una herramienta no las ve, copia la carpeta de la skill a su carpeta de skills.

## 6. Servidor MCP de memoria — solo para la skill `memoria`

La skill `memoria` usa un grafo de conocimiento que da este servidor. La memoria **del proyecto** no lo necesita (vive en `.ai-team/memory/`). Fuente: https://github.com/modelcontextprotocol/servers/tree/main/src/memory

Configuración (en el MCP de cada herramienta; en Windows usa la variante `cmd`):

```json
{
  "mcpServers": {
    "memory": {
      "command": "cmd",
      "args": ["/c", "npx", "-y", "@modelcontextprotocol/server-memory"],
      "env": { "MEMORY_FILE_PATH": "C:\\Users\\<usuario>\\.agents\\memory\\memory.jsonl" }
    }
  }
}
```

- macOS/Linux: `"command": "npx", "args": ["-y", "@modelcontextprotocol/server-memory"]`.
- Usa una ruta absoluta propia en `MEMORY_FILE_PATH` (la ruta por defecto puede borrarse con la caché de npx). Es memoria **personal**: no la pongas dentro del repositorio.
- Claude Code: `claude mcp add` o `~/.claude.json`. OpenCode y Hermes: su archivo de configuración (en Hermes, `hermes mcp`).

## 7. Plantillas de Herdr

Tras crear `.ai-team/`, copia `.ai-team/herdr/templates/*.md` a `~/.config/herdr-core/templates/` (Windows: `%APPDATA%\herdr-core\templates\`) y ajusta `command` con el CLI y el modelo de cada agente. Comprobar: `hc templates`.

## Revisión manual (sin Python)

En PowerShell, desde la raíz del proyecto:

```powershell
foreach ($c in 'hc','hermes','claude','opencode','gemini','git','node','python') { "{0,-9} {1}" -f $c, $(if (Get-Command $c -ErrorAction SilentlyContinue) { 'sí' } else { 'NO' }) }
hc --version; hc ls; hermes --version
foreach ($d in "$HOME\.agents\skills","$HOME\.claude\skills","$HOME\.config\opencode\skills") { foreach ($s in 'spec-driven-dev','memoria') { "{0} {1}: {2}" -f $d, $s, (Test-Path "$d\$s\SKILL.md") } }
hermes skills list | Select-String 'spec-driven-dev|memoria'
Get-ChildItem "$env:APPDATA\herdr-core\templates" -ErrorAction SilentlyContinue
```

En macOS/Linux, el equivalente con `command -v <cli>` y `ls ~/.agents/skills ~/.claude/skills`.
