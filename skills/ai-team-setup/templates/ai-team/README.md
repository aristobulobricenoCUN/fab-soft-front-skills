# .ai-team/ — Espacio de colaboración entre agentes

Proyecto: **{{PROJECT_NAME}}** · Estructura creada: {{FECHA}}

## Propósito

`.ai-team/` es la **memoria compartida y documental** del equipo de agentes que trabaja sobre este repositorio. Aquí se registran tareas, planes, comunicaciones relevantes, reportes y decisiones, de modo que cualquier agente (o persona) pueda saber qué se está haciendo, quién lo hace, en qué estado está y por qué se decidió algo.

No contiene código de la aplicación ni configuración ejecutable. Es documentación en Markdown, versionable con el resto del repositorio.

## Equipo

| Rol | Agente | Documento |
|---|---|---|
| Coordinator | Hermes Agent | [ROLES.md](ROLES.md#coordinator) |
| Planner | Claude Code | [ROLES.md](ROLES.md#planner) |
| Developer | OpenCode + MiniMax | [ROLES.md](ROLES.md#developer) |
| QA | Claude Code | [ROLES.md](ROLES.md#qa) |

## Cómo se usa

1. Toda solicitud se convierte en una tarea con ID único: una ficha en `tasks/items/<TASK-ID>.md` (a partir de [tasks/templates/task-template.md](tasks/templates/task-template.md)) y su fila en [tasks/backlog.md](tasks/backlog.md).
2. La tarea recorre los estados definidos en [WORKFLOW.md](WORKFLOW.md).
3. El trabajo en curso se refleja en [tasks/current.md](tasks/current.md); al cerrarse pasa a [tasks/completed.md](tasks/completed.md).
4. Cada agente deja su plan en `plans/` y su reporte en `reports/<rol>/`.
5. Las comunicaciones que generan acuerdos se registran en `messages/`; las decisiones, en [decisions/decisions.md](decisions/decisions.md).
6. Todos cumplen [RULES.md](RULES.md).

## Contenido

| Ruta | Qué contiene |
|---|---|
| `README.md` | Este documento: propósito y uso. |
| `WORKFLOW.md` | Ciclo de estados de una tarea, responsables, entradas, salidas y condiciones de avance. |
| `ROLES.md` | Responsabilidades y límites de cada rol. |
| `ARCHITECTURE.md` | Cómo se organizan y comunican los agentes. |
| `RULES.md` | Reglas obligatorias para todos los agentes. |
| `tasks/` | Backlog, tareas en curso, completadas, fichas de tarea (`items/`) y plantilla de tarea. |
| `plans/` | Planes técnicos por tarea (los escribe el Planner). |
| `messages/` | Registro de comunicaciones relevantes entre agentes. |
| `reports/` | Reportes por rol: `planner/`, `developer/`, `qa/`. |
| `decisions/` | Registro de decisiones con justificación y consecuencias. |
| `context/` | Contexto del proyecto, de su arquitectura y de sus convenciones técnicas. |

## Incorporar un agente nuevo

1. Agregar el rol (o la asignación del agente a un rol existente) en `ROLES.md`: responsabilidades, permisos y límites.
2. Indicar en `ARCHITECTURE.md` cómo se comunica (directo o mediado por el Coordinator).
3. Registrar la incorporación en `decisions/decisions.md`.
4. Si produce reportes, crear `reports/<rol>/README.md` con su formato.
5. Antes de trabajar, el agente nuevo lee, en este orden: `README.md`, `RULES.md`, `ROLES.md`, `WORKFLOW.md` y `context/`.

## Mantenimiento

- El Coordinator mantiene al día `tasks/` y vela por que cada cambio de estado quede registrado.
- Cualquier agente que detecte información desactualizada en `context/` la reporta; se corrige con autorización del Coordinator y se deja constancia en `decisions/` si cambia una convención.
- No se borran registros históricos: se marcan como obsoletos o se corrigen con una nota.
- La skill `ai-team-setup` puede volver a ejecutarse: solo crea lo que falte y nunca sobrescribe ni elimina.
