# Arquitectura del equipo de agentes

> Este documento describe la organización **prevista** del equipo. Las capacidades de herramientas externas que no se han verificado en este proyecto aparecen marcadas como **(POR VERIFICAR)**. No las des por ciertas hasta confirmarlas y registrar la verificación en `decisions/decisions.md`.

## Vista general

```
                    ┌──────────────────────────┐
     Usuario ─────▶ │  Coordinator (Hermes)    │
                    └────────────┬─────────────┘
                                 │ asigna / supervisa
          ┌──────────────────────┼──────────────────────┐
          ▼                      ▼                      ▼
  Planner (Claude Code)  Developer (OpenCode)     QA (Claude Code)
          │                      │                      │
          └──────────── lee / escribe ──────────────────┘
                                 ▼
                    .ai-team/  (memoria compartida)

        Herdr: capa de control de sesiones y comunicación (POR VERIFICAR)
```

## Componentes

### Coordinador central
Hermes Agent recibe las solicitudes, crea y asigna tareas y supervisa su avance. Es el punto único de verdad sobre el estado de cada tarea.

### Agentes especializados
Planner, Developer y QA (ver `ROLES.md`). Cada uno trabaja solo sobre las tareas que tiene asignadas y dentro del alcance definido en el plan aprobado.

### Comunicación
- **Mediada por Hermes (por defecto):** asignaciones, cambios de estado, aprobaciones y escalamiento de bloqueos pasan por el Coordinator.
- **Directa entre agentes:** permitida para aclaraciones técnicas puntuales sobre una tarea ya asignada (por ejemplo, QA pide al Developer una aclaración). Si de ella surge un acuerdo que afecta al plan, al alcance o a una decisión, se registra en `messages/` y se informa al Coordinator.
- El mecanismo técnico concreto de mensajería entre agentes es **(POR VERIFICAR)**.

### Herdr
Capa prevista para controlar sesiones de agentes y canalizar su comunicación.
- Gestión de sesiones de agentes: **(POR VERIFICAR)**.
- Envío de mensajes entre agentes: **(POR VERIFICAR)**.
- Integración con Hermes, Claude Code y OpenCode: **(POR VERIFICAR)**.

### `.ai-team/` como memoria compartida
La carpeta es la fuente documental común: tareas, planes, mensajes, reportes, decisiones y contexto. Cualquier agente que retome una tarea debe poder entender su estado leyendo solo `.ai-team/` y el repositorio.

## Integraciones

| Integración | Estado |
|---|---|
| Hermes Agent ↔ agentes | POR VERIFICAR |
| Herdr (sesiones / mensajería) | POR VERIFICAR |
| Claude Code (Planner, QA) | POR VERIFICAR en este proyecto |
| OpenCode + MiniMax (Developer) | POR VERIFICAR en este proyecto |

Cuando una capacidad se verifique, actualiza su estado aquí y registra la evidencia en `decisions/decisions.md`.
