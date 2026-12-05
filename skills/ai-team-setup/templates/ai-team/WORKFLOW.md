# Flujo de trabajo

Toda tarea recorre este ciclo de estados. El estado vigente se registra en la ficha de la tarea (`tasks/items/<TASK-ID>.md`) y en la tabla que corresponda (`tasks/backlog.md`, `tasks/current.md` o `tasks/completed.md`).

```
CREATED → PLANNING → PLANNED → APPROVED → IMPLEMENTING → REVIEW → COMPLETED
             ▲  ▲        │                                 │  ▲
             │  └────────┘ (A) plan rechazado              ▼  │
             │                                            REWORK
             └──────────── (B) defecto de diseño ────────────┘
```

- **(A)** En PLANNED, si el Coordinator (o el usuario) rechaza el plan, la tarea vuelve a PLANNING con observaciones.
- REVIEW con defectos → REWORK; tras corregir, REWORK → REVIEW.
- **(B)** Si en REWORK se ve que el defecto es del plan, la tarea vuelve a PLANNING y necesita una nueva aprobación.

## Fases

### CREATED
- **Agente:** Coordinator (Hermes).
- **Entradas:** solicitud del usuario o de otro agente.
- **Salidas:** ficha `tasks/items/<TASK-ID>.md` (plantilla `tasks/templates/task-template.md`) con ID único, objetivo, contexto y prioridad, y su fila en `tasks/backlog.md`.
- **Para avanzar:** la tarea tiene ID, objetivo claro y agente Planner asignado.

### PLANNING
- **Agente:** Planner (Claude Code).
- **Entradas:** tarea creada, `context/`, código del repositorio (solo lectura).
- **Salidas:** borrador de plan en `plans/<TASK-ID>-plan.md`: análisis, dependencias, archivos afectados, riesgos, criterios de aceptación y pruebas requeridas.
- **Para avanzar:** el plan cubre todos los campos obligatorios de la tarea y no quedan dudas bloqueantes sin escalar.

### PLANNED
- **Agente:** Planner entrega; Coordinator revisa.
- **Entradas:** plan completo.
- **Salidas:** reporte en `reports/planner/`; la tarea pasa a `tasks/current.md`.
- **Para avanzar:** el Coordinator (y el usuario, cuando la tarea lo exige) revisa el plan. Si se rechaza, vuelve a PLANNING con observaciones.

### APPROVED
- **Agente:** Coordinator.
- **Entradas:** plan revisado.
- **Salidas:** aprobación registrada en la ficha de la tarea (campos «Aprobado por» y «Fecha de aprobación») y Developer asignado. Si el plan implica una decisión relevante, se registra en `decisions/decisions.md`.
- **Para avanzar:** aprobación explícita y Developer asignado. **Sin aprobación no se implementa.**

### IMPLEMENTING
- **Agente:** Developer (OpenCode + MiniMax).
- **Entradas:** plan aprobado, `context/technical-conventions.md`.
- **Salidas:** cambios de código dentro del alcance, pruebas actualizadas, reporte en `reports/developer/`.
- **Para avanzar:** todos los puntos del plan implementados, pruebas requeridas ejecutadas y reporte entregado. Los bloqueos se informan al Coordinator y la tarea no avanza hasta resolverlos.

### REVIEW
- **Agente:** QA (Claude Code), en solo lectura por defecto.
- **Entradas:** plan aprobado, reporte del Developer, cambios realizados.
- **Salidas:** reporte en `reports/qa/` con veredicto: **aprobado** o **requiere retrabajo** (con defectos concretos).
- **Para avanzar:** a COMPLETED si todos los criterios de aceptación se cumplen y no hay regresiones; a REWORK en caso contrario.

### REWORK
- **Agente:** Developer (o Planner, si el defecto es de diseño del plan).
- **Entradas:** reporte de QA con defectos.
- **Salidas:** correcciones y reporte de retrabajo en `reports/developer/`.
- **Para avanzar:** vuelve a REVIEW. Si el defecto exige cambiar el plan, vuelve a PLANNING y requiere nueva aprobación.

### COMPLETED
- **Agente:** Coordinator.
- **Entradas:** veredicto aprobado de QA.
- **Salidas:** tarea movida a `tasks/completed.md` con su resultado y enlaces a plan y reportes.
- **Para avanzar:** estado final. Merge, push o deploy requieren autorización explícita aparte (ver `RULES.md`).

## Reglas de transición

- Solo el Coordinator cambia el estado de una tarea, salvo PLANNING→PLANNED (Planner), IMPLEMENTING→REVIEW y REWORK→REVIEW (Developer), que se notifican al Coordinator.
- Cada transición queda registrada en la tarea con fecha y agente.
- Una tarea bloqueada mantiene su estado y anota el bloqueo; no se inventan estados nuevos sin registrar la decisión.
