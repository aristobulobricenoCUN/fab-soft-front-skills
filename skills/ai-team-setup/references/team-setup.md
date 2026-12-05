# Cómo definir el equipo (`.ai-team/team.yaml`)

Objetivo: que el Coordinator sepa **qué agentes hay, cómo identificarlos y qué hace cada uno**, para asignar una tarea por agente sin que dos agentes coincidan en la misma tarea. Los datos los decide el dev; la skill detecta sesiones, pregunta, valida y escribe.

## 1. Detectar sesiones

`scripts/detect_agents.py --root <raíz>` ejecuta `hc ls --json` (Herdr) en solo lectura. Cuando la salida va a un programa, hc responde en JSON:

```json
{"terminals":[{"address":"t1r","agent":"opencode","cwd":"C:\…\agent-ceditos-adicionales",
  "state":"live","status":"idle","where":"agent-ceditos-adicionales / OpenCode"}]}
```

Una terminal es del proyecto si su `cwd` está dentro de la raíz o si `where` empieza por el nombre de la carpeta del proyecto. Con `--input <archivo>` también acepta el texto que muestra `hc ls` en una terminal.

| Campo de hc | Campo de `team.yaml` | Nota |
|---|---|---|
| `address` (`t1r`) | `direccion_herdr` | Cambia al reabrir. Hermes asigna por `alias`, que es el `--name` con el que lanza la terminal. |
| `name` (si se lanzó con `--name`) | `alias` | Si ya coincide con un alias, la terminal es de ese agente. |
| `agent` (`opencode`) | `herramienta` | Las terminales (`powershell.exe`, `bash`…) se ignoran: no son agentes. |
| `where` / `cwd` | — | Solo cuentan las terminales de este proyecto. |
| `status` (`idle`, `working`, `done`, `blocked`, `error`) | — | Informativo. El `estado` de `team.yaml` (LIBRE/OCUPADO) lo lleva el Coordinator. |

Si `hc` no está (`hc_disponible: false`) o no hay terminales del proyecto, el dev define los agentes a mano; `direccion_herdr` queda en `null` hasta que Hermes lance la terminal.

Las terminales que abrió el dev a mano (como `t1r`) no son hijas de Hermes: Hermes no recibe sus avisos con `hc wait --children`. Lo recomendado es que Hermes lance a los agentes con `hc run --bg --name <alias> <plantilla_hc> "<tarea>"` (ver `.ai-team/herdr/README.md`); las terminales existentes sirven para identificar herramientas y modelos.

## 2. Preguntar al dev (por cada agente)

Pregunta lo mínimo, en una sola ronda si es posible:

1. **Alias** fijo y único. Propón uno con la forma `<rol>-<herramienta>-<n>` (p. ej. `dev-opencode-1`).
2. **Modelo** que usa.
3. **Roles** (`coordinator`, `planner`, `developer`, `qa` o uno nuevo de `ROLES.md`). Puedes sugerir por herramienta (hermes → coordinator, claude-code → planner/qa, opencode → developer), pero que lo confirme.
4. **Capacidades** en este proyecto: qué partes o tecnologías domina.
5. **Restricciones**: qué no debe tocar.
6. **Plantilla de Herdr** (`plantilla_hc`): con qué plantilla lo lanzará Hermes. Propón las de `.ai-team/herdr/templates/` (`planner`, `developer`, `qa`) ajustando `command` al CLI y al modelo del agente; el Coordinator suele abrirlo el dev (`null`).
7. **Skills**: por defecto `[spec-driven-dev, memoria]`. Si `check_env.py` no las encontró para esa herramienta, avisa: es POR VERIFICAR.

Capacidades bien escritas son concretas y comparables con las «Capacidades requeridas» de una tarea:
- Sí: «backend Python con Google ADK», «pruebas Jest de componentes Angular», «revisión de seguridad de workflows de GitHub».
- No: «programar», «todo», «lo que haga falta».

## 3. Validar antes de escribir

- Alias únicos.
- Exactamente un agente con rol `coordinator`.
- Al menos un agente para `planner`, `developer` y `qa`; si falta alguno, avisa (las tareas se quedarán esperando en esa fase).
- Para cada Developer existe algún agente de QA distinto (regla 14 de `RULES.md`). Si solo hay un agente que cubre ambos roles, avisa al dev.
- Alias válidos como nombre de Herdr: `a-z 0-9 - _`, de 1 a 32 caracteres.
- Sin secretos (tokens, claves) en ningún campo.

Si una validación falla, explícalo y deja que el dev decida; no corrijas por tu cuenta.

## 4. Escribir

- Cada agente nuevo empieza con `estado: LIBRE` y `tarea_actual: null`.
- Actualiza `actualizado:` con la fecha de hoy.
- Cuando el equipo esté definido, quita la línea `# PENDIENTE DE DEFINIR: …` de la cabecera.
- Registra la composición o el cambio en `decisions/decisions.md`.

## 5. Proyecto con `team.yaml` existente

No lo edites sin un sí explícito. Informa de:
- **Terminales sin registrar:** aparecen en `hc ls` pero no coinciden con ningún `alias` ni `direccion_herdr`.
- **Dirección cambiada:** misma herramienta y etiqueta (o mismo `name`), pero otra dirección. Propón actualizar `direccion_herdr`.
- **Agentes sin sesión:** registrados como LIBRE u OCUPADO pero ausentes en `hc ls`. Propón `NO_DISPONIBLE` (si estaba OCUPADO, avisa: su tarea queda bloqueada según `WORKFLOW.md`).
