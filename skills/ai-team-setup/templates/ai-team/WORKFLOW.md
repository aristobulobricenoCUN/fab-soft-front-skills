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
- **Agente:** Coordinator.
- **Entradas:** solicitud del usuario o de otro agente.
- **Salidas:** ficha `tasks/items/<TASK-ID>.md` (plantilla `tasks/templates/task-template.md`) con ID único, objetivo, contexto y prioridad, y su fila en `tasks/backlog.md`.
- **Para avanzar:** la tarea tiene ID, objetivo claro y agente Planner asignado.

### PLANNING
- **Agente:** Planner.
- **Entradas:** tarea creada, `context/`, código del repositorio (solo lectura).
- **Salidas:**
  - **Con SDD** (la tarea cumple algún disparador de `spec-driven-dev`, regla 16): `specs/<feature>/spec.md`, `plan.md`, `tasks.md` y `contracts/` según esa skill. `plans/<TASK-ID>-plan.md` queda como resumen con enlaces a `specs/<feature>/`, sin duplicar contenido.
  - **Sin SDD:** plan en `plans/<TASK-ID>-plan.md`: análisis, dependencias, archivos afectados, riesgos, criterios de aceptación y pruebas requeridas.
- **Para avanzar:** el plan cubre todos los campos obligatorios de la tarea, los gates de especificación y de plan de `spec-driven-dev` se cumplen (si aplica) y no queda ningún `[NEEDS CLARIFICATION]` sin escalar. Un `[NEEDS CLARIFICATION]` abierto deja la tarea bloqueada hasta que el usuario responda (vía Coordinator).

### PLANNED
- **Agente:** Planner entrega; Coordinator revisa.
- **Entradas:** plan completo.
- **Salidas:** reporte en `reports/planner/`; la tarea pasa a `tasks/current.md`.
- **Descomposición SDD:** si el plan generó `specs/<feature>/tasks.md`, el Coordinator crea una ficha `TASK-XXXX` por cada tarea `T00x` (o por grupo coherente de ellas), con «Spec» y «Origen SDD» rellenos: `depends: T00x` pasa a «Dependencias» y `[P]` indica que puede repartirse en paralelo a otro agente (siempre que se cumpla la regla 15). La tarea original queda como tarea de feature y se completa cuando todas sus hijas están en COMPLETED.
- **Para avanzar:** el Coordinator (y el usuario, cuando la tarea lo exige) revisa el plan. Si se rechaza, vuelve a PLANNING con observaciones.

### APPROVED
- **Agente:** Coordinator.
- **Entradas:** plan revisado.
- **Salidas:** aprobación registrada en la ficha de la tarea (campos «Aprobado por» y «Fecha de aprobación») y Developer asignado. Si el plan implica una decisión relevante, se registra en `decisions/decisions.md`.
- **Para avanzar:** aprobación explícita y Developer asignado. **Sin aprobación no se implementa.**

### IMPLEMENTING
- **Agente:** Developer.
- **Entradas:** plan aprobado (y `specs/<feature>/` si aplica), `context/technical-conventions.md`, `memory/`.
- **Orden SDD:** contratos y pruebas antes del código final (test-first de `spec-driven-dev`).
- **Salidas:** cambios de código dentro del alcance, pruebas actualizadas, reporte en `reports/developer/`.
- **Para avanzar:** todos los puntos del plan implementados, pruebas requeridas ejecutadas y reporte entregado. Los bloqueos se informan al Coordinator y la tarea no avanza hasta resolverlos.

### REVIEW
- **Agente:** QA (distinto del Developer de la tarea), en solo lectura por defecto.
- **Entradas:** plan aprobado, criterios de aceptación de `spec.md` (si aplica), reporte del Developer, cambios realizados.
- **Verifica:** cada criterio de aceptación y el gate de ejecución de `spec-driven-dev`.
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
- **Salidas:** tarea movida a `tasks/completed.md` con su resultado y enlaces a plan y reportes. El Coordinator consolida en `memory/lessons.md` los «Aprendizajes» de los reportes de la tarea (regla 17) y, si aplica, marca `T00x` como hecha en `specs/<feature>/tasks.md`.
- **Para avanzar:** estado final. Merge, push o deploy requieren autorización explícita aparte (ver `RULES.md`).

## Asignación y despacho

El Coordinator reparte el trabajo usando `team.yaml` (quién existe, qué hace, si está libre) y ejecuta a los agentes con Herdr según `herdr/README.md`. Objetivo: que cada agente trabaje en paralelo en **una** tarea distinta y que ninguna tarea tenga **dos** agentes a la vez (reglas 11-15 y 18-19 de `RULES.md`).

1. **Disparador.** El Coordinator espera con `hc wait --children any`. Despierta cuando un agente le reporta (`<hc from="tN alias">TASK-XXXX … lista|bloqueada: …</hc>`) o deja de trabajar (`idle`/`done`, `blocked`, `error`, o termina). Para agentes que no son sus hijos usa `hc wait <alias>`.
2. **Liberar.** El Coordinator comprueba que el reporte existe en `reports/<rol>/`, registra la transición en la ficha, y en `team.yaml` pone al agente en `estado: LIBRE` y `tarea_actual: null`. Sin reporte, pide al agente que lo entregue; no lo libera.
3. **Elegir tarea.** Candidatas: tareas cuya fase actual necesita un rol (PLANNING → planner, APPROVED/REWORK → developer, REVIEW → qa), sin agente trabajando en ellas, con sus dependencias en COMPLETED y sin archivos en común con otra tarea en IMPLEMENTING o REWORK. Orden: prioridad (Alta, Media, Baja) y, a igual prioridad, el ID más antiguo.
4. **Elegir agente.** Un agente `LIBRE` que tenga ese rol y cuyas `capacidades` cubran las «Capacidades requeridas» de la ficha, y que no tenga `restricciones` que la excluyan. En REWORK se prefiere al Developer que la implementó; en REVIEW se excluye a ese Developer (regla 14).
5. **Reservar antes de avisar.** Primero escribe: en la ficha, «Agente asignado» (alias) y «Sesión Herdr», más una fila en el historial; en `team.yaml`, `estado: OCUPADO` y `tarea_actual`. Solo después envía el mensaje de asignación (`herdr/assignment-message.md`):
   - Si el alias no tiene terminal viva: `hc run --bg --name <alias> --cwd <repo-o-worktree> <plantilla_hc> "<mensaje>"`, y comprueba `first_message.sent`.
   - Si está vivo y libre: `hc send --if idle <alias> "<mensaje>"`.
   - Si el envío falla, lee la pantalla (`hc read <alias>`) antes de reintentar; si no se puede entregar, deshaz la reserva y anota el motivo.
6. **Sin agente apto.** La tarea espera en su estado actual con la nota «esperando agente <rol>». Nunca se quita una tarea a un agente `OCUPADO` para dársela a otro.
7. **Bloqueo y sesión caída.** Si el agente queda en `blocked`, el Coordinator lee su pantalla y escala al usuario (nunca `--force`). Si su terminal desaparece de `hc ls` o queda `finished` sin reporte, el agente pasa a `NO_DISPONIBLE` y la tarea conserva su estado con una nota de bloqueo. Solo se reasigna después de revisar el trabajo parcial que dejó (o con el visto bueno del usuario).

Cada vez que un agente queda libre se repite el ciclo desde el paso 3, hasta que no haya tareas candidatas o agentes libres.

## Reglas de transición

- Solo el Coordinator cambia el estado de una tarea y escribe en `tasks/` (regla 18). El Planner (PLANNING→PLANNED) y el Developer (IMPLEMENTING→REVIEW, REWORK→REVIEW) solicitan su transición al entregar el reporte y avisar con `hc send`; el Coordinator la registra.
- Cada transición queda registrada en la tarea con fecha y agente.
- Una tarea bloqueada mantiene su estado y anota el bloqueo; no se inventan estados nuevos sin registrar la decisión.
