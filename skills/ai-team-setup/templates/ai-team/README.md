# .ai-team/ — Espacio de colaboración entre agentes

Proyecto: **{{PROJECT_NAME}}** · Estructura creada: {{FECHA}}

## Propósito

`.ai-team/` es la **memoria compartida y documental** del equipo de agentes que trabaja sobre este repositorio. Aquí se registran tareas, planes, comunicaciones relevantes, reportes y decisiones, de modo que cualquier agente (o persona) pueda saber qué se está haciendo, quién lo hace, en qué estado está y por qué se decidió algo.

No contiene código de la aplicación ni configuración ejecutable. Es documentación en Markdown, versionable con el resto del repositorio.

## Equipo

El equipo puede tener tantos agentes como haga falta. Quién lo forma (alias, herramienta, modelo, sesión de Herdr), qué hace cada uno y si está libre se registra en [team.yaml](team.yaml); cómo leerlo y mantenerlo, en [TEAM.md](TEAM.md). Las funciones de cada rol (Coordinator, Planner, Developer, QA y los que se añadan) están en [ROLES.md](ROLES.md).

Una tarea por agente y un agente por tarea, a la vez: el Coordinator reparte el trabajo según «Asignación y despacho» de [WORKFLOW.md](WORKFLOW.md).

## Cómo se usa

1. Toda solicitud se convierte en una tarea con ID único: una ficha en `tasks/items/<TASK-ID>.md` (a partir de [tasks/templates/task-template.md](tasks/templates/task-template.md)) y su fila en [tasks/backlog.md](tasks/backlog.md).
2. La tarea recorre los estados definidos en [WORKFLOW.md](WORKFLOW.md).
3. El trabajo en curso se refleja en [tasks/current.md](tasks/current.md); al cerrarse pasa a [tasks/completed.md](tasks/completed.md).
4. El Planner especifica con la skill `spec-driven-dev` en `specs/<feature>/` (resumen en `plans/`); cada agente deja su reporte en `reports/<rol>/` y avisa al Coordinator por Herdr (`herdr/README.md`).
5. Lo aprendido se consolida en `memory/` y todos lo leen antes de cada tarea.
6. Las comunicaciones que generan acuerdos se registran en `messages/`; las decisiones, en [decisions/decisions.md](decisions/decisions.md).
7. Todos cumplen [RULES.md](RULES.md).

## Contenido

| Ruta | Qué contiene |
|---|---|
| `README.md` | Este documento: propósito y uso. |
| `WORKFLOW.md` | Ciclo de estados de una tarea, responsables, entradas, salidas y condiciones de avance. |
| `ROLES.md` | Responsabilidades y límites de cada rol. |
| `team.yaml` | Registro del equipo: agentes, roles, capacidades, sesión y estado. Fuente de verdad para asignar. |
| `TEAM.md` | Cómo leer y mantener `team.yaml`. |
| `herdr/` | Protocolo para ejecutar y hablar con los agentes en Herdr (`hc`), mensaje de asignación y plantillas de Herdr de ejemplo por rol. |
| `memory/` | Memoria compartida del proyecto: lecciones aprendidas (la consolida el Coordinator). |
| `ARCHITECTURE.md` | Cómo se organizan y comunican los agentes. |
| `RULES.md` | Reglas obligatorias para todos los agentes. |
| `tasks/` | Backlog, tareas en curso, completadas, fichas de tarea (`items/`) y plantilla de tarea. |
| `plans/` | Planes técnicos por tarea (los escribe el Planner). |
| `messages/` | Registro de comunicaciones relevantes entre agentes. |
| `reports/` | Reportes por rol: `planner/`, `developer/`, `qa/`. |
| `decisions/` | Registro de decisiones con justificación y consecuencias. |
| `context/` | Contexto del proyecto, de su arquitectura y de sus convenciones técnicas. |

## Incorporar un agente nuevo

1. Añadir su entrada en `team.yaml` (alias, herramienta, modelo, sesión, roles, capacidades, restricciones), con `estado: LIBRE`. Lo define el dev; ver `TEAM.md`.
2. Si cubre un rol que no existe, crearlo antes en `ROLES.md` («Agregar roles») y, si produce reportes, crear `reports/<rol>/README.md` con su formato.
3. Registrar la incorporación en `decisions/decisions.md`.
4. Si el Coordinator lo va a lanzar, crear su plantilla de Herdr (ver `herdr/templates/`) y anotarla en `plantilla_hc`.
5. Antes de trabajar, el agente nuevo lee, en este orden: `README.md`, `RULES.md`, `ROLES.md`, `TEAM.md`, `WORKFLOW.md`, `memory/` y `context/`.

## Mantenimiento

- El Coordinator mantiene al día `tasks/` y vela por que cada cambio de estado quede registrado.
- Cualquier agente que detecte información desactualizada en `context/` la reporta; se corrige con autorización del Coordinator y se deja constancia en `decisions/` si cambia una convención.
- No se borran registros históricos: se marcan como obsoletos o se corrigen con una nota.
- La skill `ai-team-setup` puede volver a ejecutarse: solo crea lo que falte y nunca sobrescribe ni elimina.
