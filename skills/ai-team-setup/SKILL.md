---
name: ai-team-setup
description: Crea o completa, de forma idempotente, la carpeta documental .ai-team/ en la raíz del repositorio para coordinar un equipo de agentes (Hermes Agent como Coordinator, Claude Code como Planner y QA, OpenCode + MiniMax como Developer y otros que se incorporen) - README, WORKFLOW con estados CREATED a COMPLETED, ROLES, ARCHITECTURE, RULES, tareas, planes, mensajes, reportes por rol, decisiones y contexto del proyecto obtenido de su configuración real. Úsala cuando pidan preparar, inicializar, completar o reparar .ai-team/ o el espacio de colaboración entre agentes. Solo crea lo que falta; nunca sobrescribe, nunca elimina y nunca toca código. No instala ni orquesta agentes.
argument-hint: "[ruta-raíz-del-proyecto]"
allowed-tools: Bash(python3 *scaffold.py*) Bash(python *scaffold.py*) Bash(py *scaffold.py*) PowerShell(python3 *scaffold.py*) PowerShell(python *scaffold.py*) PowerShell(py *scaffold.py*)
license: MIT
metadata:
  version: "1.0.0"
---

# ai-team-setup — Espacio documental `.ai-team/`

Crea o completa `.ai-team/` en la raíz del proyecto a partir de las plantillas de `templates/ai-team/`. El script `scripts/scaffold.py` hace la parte mecánica y garantiza la seguridad: solo crea archivos inexistentes (apertura exclusiva), no borra, no escribe fuera de `.ai-team/`.

## Garantías (no negociables)

- **Nunca sobrescribir** un archivo existente de `.ai-team/` sin autorización explícita del usuario en este turno.
- **Nunca eliminar** archivos ni directorios.
- **Nunca modificar** código fuente ni ningún archivo fuera de `.ai-team/`.
- **Idempotente:** repetir la skill no duplica ni destruye contenido.
- Fuera de alcance: instalar Hermes, Herdr, Claude Code u OpenCode; crear agentes o sesiones; orquestar; enviar mensajes; configurar modelos o MCP; tocar configuración global; implementar funcionalidades. Si te lo piden aquí, dilo y no lo hagas.

## Procedimiento

1. **Ejecuta el script** (prueba `python3`, luego `python`, luego `py -3`):
   ```
   python3 "${CLAUDE_SKILL_DIR}/scripts/scaffold.py"
   ```
   Si el usuario pasó una ruta (`$ARGUMENTS`), añade `--root "<ruta>"`. Usa `--dry-run` si solo quiere ver qué se haría.
   - El script detecta la raíz: `git rev-parse --show-toplevel`; si no hay git, el primer ancestro con archivos de proyecto (`package.json`, `pyproject.toml`, `go.mod`…).
   - **Código 2 (raíz no fiable):** no adivines. Pregunta al usuario la raíz y repite con `--root`.
   - **Código 3 (conflictos):** algo existe con otro tipo (p. ej. `.ai-team` es un archivo). Informa y no lo resuelvas por tu cuenta.
   - Si la raíz detectada difiere del directorio de trabajo (monorepo), menciónalo en el resumen.

2. **Completa `context/`** solo en los archivos que aparecen en `CREADOS` en esta ejecución (aún son plantilla). Sigue [references/context-inspection.md](references/context-inspection.md): lee la configuración y documentación reales del proyecto en solo lectura y sustituye `PENDIENTE DE DEFINIR` únicamente por datos verificados, citando la fuente. Para editar usa `Edit` sobre esos archivos recién creados; nunca `Write` sobre un archivo existente.
   - Si un archivo de `context/` **ya existía**, no lo edites. Si aún tiene pendientes, ofrece actualizarlo y hazlo solo con un sí explícito.

3. **Resume al usuario**, en español:
   - Raíz usada y cómo se detectó.
   - **Creado:** archivos nuevos.
   - **Ya existía:** archivos no tocados.
   - **Pendiente:** archivos con `PENDIENTE DE DEFINIR` (qué falta y quién debería definirlo), capacidades `POR VERIFICAR` de `ARCHITECTURE.md` y conflictos, si los hubo.
   - Recuérdale que `.ai-team/` no se ha confirmado en git (no hagas commit).

## Si no hay Python

Reproduce el script a mano: recorre `${CLAUDE_SKILL_DIR}/templates/ai-team/`, y para cada archivo comprueba primero si existe en `<raíz>/.ai-team/` (Glob o `Test-Path`). Crea con `Write` **solo** los inexistentes, sustituyendo `{{PROJECT_NAME}}` (nombre en `package.json`/`pyproject.toml` o el del directorio) y `{{FECHA}}` (AAAA-MM-DD). Después sigue en el paso 2.

## Archivos de la skill

- `templates/ai-team/` — plantillas de toda la estructura (fuente única; edítalas aquí para cambiar lo que se genera).
- `scripts/scaffold.py` — creación segura e idempotente y resumen (texto + línea `JSON:`).
- `references/context-inspection.md` — qué inspeccionar y cómo redactar `context/`.
