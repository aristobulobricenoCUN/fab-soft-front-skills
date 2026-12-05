# Arquitectura del equipo de agentes

> Este documento describe la organización **prevista** del equipo. Las capacidades de herramientas externas que no se han verificado en este proyecto aparecen marcadas como **(POR VERIFICAR)**. No las des por ciertas hasta confirmarlas y registrar la verificación en `decisions/decisions.md`.

## Vista general

```
                    ┌──────────────────────────┐
     Usuario ─────▶ │       Coordinator        │ ◀── lee/actualiza team.yaml
                    └────────────┬─────────────┘
                                 │ asigna (1 tarea por agente) / supervisa
          ┌───────────────┬──────┴────────┬───────────────┐
          ▼               ▼               ▼               ▼
      Planner(s)     Developer(s)       QA(s)      otros roles…
          │               │               │               │
          └───────────────┴─── lee / escribe ─────────────┘
                                 ▼
                    .ai-team/  (memoria compartida)

        Herdr (`hc`): ejecuta a cada agente en su terminal; asignaciones y avisos
```

Los agentes concretos que cubren cada rol (Hermes, Claude Code, OpenCode u otros) y sus capacidades se registran en `team.yaml`; este documento no los fija.

## Componentes

### Coordinador central
El agente con rol `coordinator` (exactamente uno) recibe las solicitudes, crea y asigna tareas y supervisa su avance. Es el punto único de verdad sobre el estado de cada tarea y de cada agente (`team.yaml`). Reparte el trabajo según «Asignación y despacho» de `WORKFLOW.md`.

### Agentes especializados
Cualquier número de agentes con roles de `ROLES.md`. Cada uno trabaja en una sola tarea a la vez, solo sobre la que tiene asignada y dentro del alcance del plan aprobado.

### Comunicación
- **Mediada por el Coordinator (por defecto):** asignaciones, cambios de estado, aprobaciones y escalamiento de bloqueos pasan por el Coordinator.
- **Directa entre agentes:** permitida para aclaraciones técnicas puntuales sobre una tarea ya asignada (por ejemplo, QA pide al Developer una aclaración). Si de ella surge un acuerdo que afecta al plan, al alcance o a una decisión, se registra en `messages/` y se informa al Coordinator.
- El mecanismo técnico es Herdr: asignaciones con `hc run`/`hc send` y avisos de fin o bloqueo con `hc send $HC_TERMINAL_ID` (ver `herdr/README.md`). Lo relevante siempre queda escrito en `.ai-team/`.

### Herdr
Ejecuta a los agentes en terminales que siguen vivas (herdr-core, CLI `hc`). Cada agente corre en una terminal cuyo nombre es su `alias` de `team.yaml` (`hc run --bg --name <alias> <plantilla_hc> "<tarea>"`). Las plantillas de Herdr fijan el CLI y el modelo de cada rol (`herdr/templates/`).
- Listar terminales y su estado (`hc ls`, `hc get`): disponible.
- Lanzar agentes como hijos del Coordinator (`hc run --bg --name`): disponible.
- Enviar instrucciones (`hc send`) y leer su pantalla (`hc read`): disponible.
- Esperar a que terminen o reporten (`hc wait --children`): disponible.
- Estados que reporta cada agente: `idle`, `working`, `done`, `blocked`, `error`.

### Hermes
Agente con rol `coordinator`. Lee `.ai-team/` y usa `hc` desde su terminal para despachar. Hermes tiene su propio tablero (`hermes kanban`), pero **no se usa** en este estándar: la fuente de verdad de las tareas es `.ai-team/tasks/` (ver DEC-0003 en `decisions/decisions.md`).

### Skills comunes
Todos los agentes deben tener disponibles `spec-driven-dev` (planificación y lista de tareas, regla 16) y `memoria` (memoria personal, regla 17). La memoria compartida del proyecto es `memory/`.

### `.ai-team/` como memoria compartida
La carpeta es la fuente documental común: equipo, tareas, planes, mensajes, reportes, decisiones, memoria y contexto. Cualquier agente que retome una tarea debe poder entender su estado leyendo solo `.ai-team/`, `specs/` y el repositorio. Solo el Coordinator escribe los archivos compartidos (regla 18).

## Requisitos del entorno

Se comprueban con `scripts/check_env.py` de la skill `ai-team-setup` (solo lectura):

- Herdr core (`hc`) instalado y respondiendo (`hc ls`).
- Hermes Agent instalado.
- Al menos un CLI de agente (Claude Code, OpenCode, Gemini, Codex…), con su modelo configurado.
- Las skills `spec-driven-dev` y `memoria` visibles para cada herramienta del equipo.
- Plantillas de Herdr para los roles que se lanzan (`~/.config/herdr-core/templates/`).

## Integraciones

| Integración | Estado |
|---|---|
| Herdr: listar, lanzar, enviar, leer y esperar (`hc` ≥ 0.1.22) | Disponible |
| Hermes como Coordinator usando `hc` | POR VERIFICAR en este proyecto |
| Skills `spec-driven-dev` y `memoria` en cada herramienta | POR VERIFICAR con `check_env.py` |
| Cada agente de `team.yaml` en este proyecto | POR VERIFICAR al incorporarlo |

Cuando una capacidad se verifique, actualiza su estado aquí y registra la evidencia en `decisions/decisions.md`.
