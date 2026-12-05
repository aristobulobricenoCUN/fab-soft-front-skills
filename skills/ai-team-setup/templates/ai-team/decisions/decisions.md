# Registro de decisiones

Cada decisión relevante (técnica, de proceso o de alcance) se añade al final con el siguiente formato. No se borran decisiones: si una se revierte, se registra una nueva que la reemplaza y se marca la anterior como **Reemplazada por DEC-XXXX**.

```markdown
## DEC-0000 · <Título>
- **Fecha:**
- **Tarea relacionada:** TASK-XXXX / ninguna
- **Decidido por:**
- **Estado:** VIGENTE | REEMPLAZADA POR DEC-XXXX
- **Contexto:** qué problema o pregunta la motivó.
- **Decisión:** qué se decidió.
- **Justificación:** por qué; alternativas consideradas.
- **Consecuencias:** qué implica, qué cambia, riesgos asumidos.
```

---

## DEC-0001 · Adopción de `.ai-team/` como memoria compartida
- **Fecha:** {{FECHA}}
- **Tarea relacionada:** ninguna
- **Decidido por:** PENDIENTE DE DEFINIR
- **Estado:** VIGENTE
- **Contexto:** varios agentes colaboran sobre el repositorio y necesitan una fuente común de tareas, planes y decisiones.
- **Decisión:** usar `.ai-team/` con la estructura y reglas definidas en `README.md` y `RULES.md`.
- **Justificación:** documentación versionada junto al código, legible por personas y por agentes.
- **Consecuencias:** todos los agentes deben leer y actualizar `.ai-team/` según `WORKFLOW.md`.

> DEC-0002 queda reservada para la composición del equipo (se registra al definir `team.yaml`).

## DEC-0003 · Herdr ejecuta, `.ai-team/` registra; no se usa `hermes kanban`
- **Fecha:** {{FECHA}}
- **Tarea relacionada:** ninguna
- **Decidido por:** estándar de la Fábrica de Software (skill `ai-team-setup`)
- **Estado:** VIGENTE
- **Contexto:** Hermes trae un tablero propio (`hermes kanban`, SQLite, asigna a perfiles de Hermes) y Herdr ejecuta agentes heterogéneos (Claude Code, OpenCode, Gemini…) en terminales.
- **Decisión:** las tareas, el equipo y la memoria del proyecto viven solo en `.ai-team/`; los agentes se ejecutan y comunican con Herdr (`hc`) según `herdr/README.md`. No se usa `hermes kanban` para este proyecto.
- **Justificación:** una sola fuente de verdad, versionada en git y legible por cualquier agente y por personas; `hermes kanban` no gestiona terminales de Herdr de otras herramientas.
- **Consecuencias:** el Coordinator mantiene `tasks/` y `team.yaml` a mano siguiendo `WORKFLOW.md`; si en el futuro se adopta el kanban, se registra una decisión que reemplace a esta.
