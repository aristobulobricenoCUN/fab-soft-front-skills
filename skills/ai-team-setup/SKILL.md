---
name: ai-team-setup
description: Instala el estándar multiagente de la Fábrica de Software en un repositorio - crea o completa, de forma idempotente, la carpeta .ai-team/ con la que Hermes (Coordinator) reparte el trabajo a agentes ejecutados en Herdr (hc) - Claude Code, OpenCode, Gemini u otros - con una tarea por agente y un agente por tarea. Genera WORKFLOW (CREATED a COMPLETED y despacho con hc), RULES, ROLES, registro del equipo team.yaml (roles y capacidades que define el dev; detecta las sesiones existentes con hc ls), protocolo y plantillas de Herdr, memoria compartida, integración con las skills spec-driven-dev y memoria, tareas, planes, reportes, decisiones y contexto del proyecto. Úsala cuando pidan preparar, inicializar, completar o reparar .ai-team/, validar el entorno Herdr/Hermes, o definir o actualizar los agentes del equipo. Solo crea lo que falta; nunca sobrescribe sin un sí explícito, nunca elimina y nunca toca código. No instala herramientas, no lanza agentes ni despacha tareas.
argument-hint: "[ruta-raíz-del-proyecto]"
allowed-tools: Bash(python3 *scaffold.py*) Bash(python *scaffold.py*) Bash(py *scaffold.py*) PowerShell(python3 *scaffold.py*) PowerShell(python *scaffold.py*) PowerShell(py *scaffold.py*) Bash(python3 *detect_agents.py*) Bash(python *detect_agents.py*) Bash(py *detect_agents.py*) PowerShell(python3 *detect_agents.py*) PowerShell(python *detect_agents.py*) PowerShell(py *detect_agents.py*) Bash(hc ls) PowerShell(hc ls) Bash(python3 *check_env.py*) Bash(python *check_env.py*) Bash(py *check_env.py*) PowerShell(python3 *check_env.py*) PowerShell(python *check_env.py*) PowerShell(py *check_env.py*) Bash(hc ls --json) PowerShell(hc ls --json) Bash(hc --version) PowerShell(hc --version) Bash(hc templates) PowerShell(hc templates) Bash(hermes --version) PowerShell(hermes --version)
license: MIT
metadata:
  version: "1.4.0"
---

# ai-team-setup — Espacio documental `.ai-team/`

Crea o completa `.ai-team/` en la raíz del proyecto a partir de las plantillas de `templates/ai-team/`. El script `scripts/scaffold.py` hace la parte mecánica y garantiza la seguridad: solo crea archivos inexistentes (apertura exclusiva), no borra, no escribe fuera de `.ai-team/`.

Es el **estándar multiagente de la Fábrica de Software**:
- **Herdr** (`hc`) ejecuta a cada agente en su terminal, con el CLI y el modelo que fija su plantilla de Herdr.
- **Hermes**, como Coordinator, reparte el trabajo con `hc` siguiendo `.ai-team/WORKFLOW.md` («Asignación y despacho»): una tarea por agente, un agente por tarea.
- **`.ai-team/`** es el canal y la memoria compartida: equipo (`team.yaml`, que define el dev), tareas, specs y planes, reportes, decisiones, memoria (`memory/`) y contexto.
- Todos los agentes usan **`spec-driven-dev`** para especificar y obtener la lista de tareas, y **`memoria`** solo para su memoria personal.

Requisitos: Herdr, Hermes, al menos un CLI de agente con su modelo y esas dos skills. La skill **no instala nada**: los comprueba en el paso 0 y, si falta algo (p. ej. un compañero que empieza de cero), le dice al dev qué falta y cómo instalarlo, con la guía [references/requirements.md](references/requirements.md).

## Garantías (no negociables)

- **Nunca sobrescribir** un archivo existente de `.ai-team/` sin autorización explícita del usuario en este turno.
- **Nunca eliminar** archivos ni directorios (tampoco entradas de `team.yaml`: un agente se retira con `estado: NO_DISPONIBLE`).
- **Nunca modificar** código fuente ni ningún archivo fuera de `.ai-team/`.
- **Idempotente:** repetir la skill no duplica ni destruye contenido.
- **Nunca inventar** roles ni capacidades de un agente: los define el dev.
- Fuera de alcance: instalar Hermes, Herdr, CLI de agentes o skills; lanzar, cerrar o mandar mensajes a terminales (de Herdr solo se usan `hc ls --json`, `hc --version` y `hc templates`, en lectura); despachar tareas (lo hace Hermes); configurar modelos o MCP; escribir en `~/.config/herdr-core` u otra configuración global (las plantillas de Herdr se generan como ejemplo dentro de `.ai-team/herdr/templates/`); modificar las skills `memoria` o `spec-driven-dev`; implementar funcionalidades. Si te lo piden aquí, dilo y no lo hagas.

## Procedimiento

0. **Comprueba el entorno** (solo lectura):
   ```
   python3 "${CLAUDE_SKILL_DIR}/scripts/check_env.py" --root "<raíz>"
   ```
   Informa de git, node, `hc`, `hermes` y los CLI de agentes (con versión), si el core de Herdr responde, las plantillas de Herdr, en qué herramientas son visibles `spec-driven-dev` y `memoria`, y si hay MCP de memoria. Termina con **«QUÉ FALTA Y CÓMO RESOLVERLO»**: cada pendiente con su comando o enlace (lista `pendientes` del JSON).
   - **Si no se puede ejecutar** (no hay Python): haz la «Revisión manual» de [references/requirements.md](references/requirements.md) y añade Python a los pendientes.
   - **Código 4** (falta algo obligatorio: Herdr, Hermes, un CLI de agente, el core de Herdr o una skill exigida): muestra al dev la lista de pendientes en el orden de [references/requirements.md](references/requirements.md), con sus comandos, y explica que tiene que instalarlos él (o pedirte que ejecutes uno concreto). Pregunta si quiere crear `.ai-team/` igualmente ahora (la estructura sirve sin las herramientas) o volver a ejecutar la skill después de instalar. No sigas sin esa respuesta.
   - Lo `recomendado` (MCP de memoria, plantillas de Herdr) se informa en el resumen final; no bloquea.
   - Un «no» en una sola herramienta es POR VERIFICAR (puede leer skills de otra carpeta).
   - No instales, no configures y no ejecutes comandos de instalación por tu cuenta: solo si el dev te pide ejecutar uno en concreto.

1. **Ejecuta el script** (prueba `python3`, luego `python`, luego `py -3`):
   ```
   python3 "${CLAUDE_SKILL_DIR}/scripts/scaffold.py"
   ```
   Si el usuario pasó una ruta (`$ARGUMENTS`), añade `--root "<ruta>"`. Usa `--dry-run` si solo quiere ver qué se haría (también anticipa los pendientes de lo que se crearía).
   - `${CLAUDE_SKILL_DIR}` es la carpeta de este SKILL.md. Si en el comando llega sin sustituir (en PowerShell se leería como una variable vacía), escribe la ruta absoluta de esta skill en su lugar.
   - El script detecta la raíz: `git rev-parse --show-toplevel`; si no hay git, el primer ancestro con archivos de proyecto (`package.json`, `pyproject.toml`, `go.mod`…).
   - **Código 1:** no se encuentran las plantillas de la skill. Informa; la instalación de la skill está incompleta.
   - **Código 2 (raíz no fiable):** no hay raíz reconocible, o la raíz (detectada o pasada con `--root`) es el directorio personal o la raíz del disco. No adivines: pregunta al usuario la carpeta del proyecto y repite con `--root`.
   - **Código 3 (conflictos):** algo existe con otro tipo (p. ej. `.ai-team` es un archivo) o es un enlace simbólico. Informa y no lo resuelvas por tu cuenta.
   - Si la raíz detectada difiere del directorio de trabajo (monorepo), menciónalo en el resumen.

2. **Define el equipo** (`team.yaml`). Sigue [references/team-setup.md](references/team-setup.md).
   - Detecta las sesiones del proyecto (solo lectura):
     ```
     python3 "${CLAUDE_SKILL_DIR}/scripts/detect_agents.py" --root "<raíz>"
     ```
   - **Si `team.yaml` está en `CREADOS`:**
     - Con agentes detectados: muéstralos (dirección, herramienta, estado) y pregunta al dev, por cada uno, alias, modelo, roles, capacidades, restricciones y `plantilla_hc` (la plantilla de Herdr con la que Hermes lo lanzará; propone las de `.ai-team/herdr/templates/`). Puedes *sugerir* roles por herramienta (hermes → coordinator, claude-code → planner/qa, opencode → developer), marcados como sugerencia; nunca los registres sin su confirmación.
     - Sin agentes o sin `hc` (`hc_disponible: false`): pide al dev la lista de agentes del proyecto. La skill no crea sesiones; si faltan, el dev las abre en Herdr y puede volver a ejecutar la skill para anotar las sesiones.
     - Valida antes de escribir: alias únicos y válidos como nombre de Herdr (`a-z 0-9 - _`, máx. 32); exactamente un `coordinator`; cada rol del flujo (planner, developer, qa) con al menos un agente; un agente de QA distinto de cada Developer (regla 14); y, con el resultado del paso 0, que la herramienta de cada agente vea `spec-driven-dev` y `memoria` (si no, avisa). Si algo falla, díselo al dev y deja que decida.
     - Escribe con `Edit` las entradas en el `team.yaml` recién creado (sustituye `agentes: []` y quita la línea `PENDIENTE DE DEFINIR` cuando el equipo quede definido). Si `decisions/decisions.md` también es nuevo, añade `DEC-0002 · Composición del equipo` con los alias y roles.
   - **Si `team.yaml` ya existía:** no lo edites. Compara con la detección e informa de las diferencias (detalle en `references/team-setup.md`, sección 5): terminales sin registrar, agentes cuya `direccion_herdr` cambió y agentes registrados cuya terminal no aparece. Ofrece actualizarlo y hazlo solo con un sí explícito.

3. **Completa `context/`** solo en los archivos que aparecen en `CREADOS` en esta ejecución (aún son plantilla). Sigue [references/context-inspection.md](references/context-inspection.md): lee la configuración y documentación reales del proyecto en solo lectura y sustituye `PENDIENTE DE DEFINIR` únicamente por datos verificados, citando la fuente. Para editar usa `Edit` sobre esos archivos recién creados; nunca `Write` sobre un archivo existente.
   - Si un archivo de `context/` **ya existía**, no lo edites. Si aún tiene pendientes, ofrece actualizarlo y hazlo solo con un sí explícito.

4. **Resume al usuario**, en español:
   - Raíz usada y cómo se detectó.
   - **Creado:** archivos nuevos.
   - **Ya existía:** archivos no tocados.
   - **Entorno:** resultado del paso 0 (qué falta o está POR VERIFICAR).
   - **Equipo:** agentes registrados (alias · herramienta · plantilla · roles), o por qué quedó pendiente.
   - **Siguiente paso para el dev:** copiar y ajustar las plantillas de `.ai-team/herdr/templates/` en `~/.config/herdr-core/templates/` (Windows: `%APPDATA%\herdr-core\templates\`), y arrancar Hermes en la raíz del proyecto dentro de Herdr (`hc run --keep --name coordinator-hermes hermes`, con el alias que tenga en `team.yaml`) indicándole que actúe como Coordinator según `.ai-team/`.
   - **Pendiente:** archivos con `PENDIENTE DE DEFINIR` (qué falta y quién debería definirlo; lista `pending` del JSON), capacidades `POR VERIFICAR` (lista `to_verify`, normalmente `ARCHITECTURE.md`) y conflictos, si los hubo.
   - Recuérdale que `.ai-team/` no se ha confirmado en git (no hagas commit).

## Añadir, cambiar o retirar un agente

Cuando lo pidan sobre un `.ai-team/` que ya existe: la petición explícita del dev es la autorización para editar `team.yaml`, solo en lo pedido. Ejecuta `detect_agents.py` si hace falta la sesión, pregunta lo que falte (roles, capacidades), aplica las validaciones del paso 2, edita la entrada (retirar = `estado: NO_DISPONIBLE`, nunca borrar) y registra la decisión en `decisions/decisions.md`. Sigue `TEAM.md` de ese proyecto.

## Si no hay Python

Paso 0: haz la «Revisión manual» de `references/requirements.md` y, junto con los pendientes, sugiere instalar Python 3.8+ (https://www.python.org/downloads/).

Paso 1: reproduce el script a mano: recorre `${CLAUDE_SKILL_DIR}/templates/ai-team/`, y para cada archivo comprueba primero si existe en `<raíz>/.ai-team/` (Glob o `Test-Path`). Crea con `Write` **solo** los inexistentes, sustituyendo `{{PROJECT_NAME}}` (nombre en `package.json`/`pyproject.toml` o el del directorio) y `{{FECHA}}` (AAAA-MM-DD). Para detectar agentes, ejecuta `hc ls --json` e interpreta sus campos como explica `references/team-setup.md`. Después sigue en el paso 2.

## Archivos de la skill

- `templates/ai-team/` — plantillas de toda la estructura, `team.yaml` incluido (fuente única; edítalas aquí para cambiar lo que se genera).
- `scripts/scaffold.py` — creación segura e idempotente y resumen (texto + línea `JSON:`).
- `scripts/detect_agents.py` — lee `hc ls --json` y devuelve las sesiones de agentes del proyecto (texto + línea `JSON:`).
- `scripts/check_env.py` — comprueba Herdr, Hermes, CLI de agentes, plantillas de Herdr y skills exigidas (texto + línea `JSON:`).
- `references/team-setup.md` — cómo definir el equipo con el dev y validar `team.yaml`.
- `references/requirements.md` — requisitos, cómo instalar cada uno (Windows y macOS/Linux) y revisión manual sin Python.
- `references/context-inspection.md` — qué inspeccionar y cómo redactar `context/`.
