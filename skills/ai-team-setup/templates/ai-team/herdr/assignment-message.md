# Mensaje de asignación

Formato estándar del mensaje que el Coordinator envía a un agente (en `hc run … "<mensaje>"` o en `hc send <alias> "<mensaje>"`). Debe ser corto: el detalle vive en `.ai-team/`, el mensaje solo dice dónde.

```text
[.ai-team] <TASK-ID> · rol: <planner|developer|qa> · fase: <PLANNING|IMPLEMENTING|REWORK|REVIEW>
Ficha: .ai-team/tasks/items/<TASK-ID>.md
Spec/plan: specs/<feature>/ (o .ai-team/plans/<TASK-ID>-plan.md)
Alcance: solo los archivos de «Archivos afectados» de la ficha. No lances otros agentes.
Antes de empezar lee: .ai-team/RULES.md, .ai-team/ROLES.md (tu rol), .ai-team/memory/README.md y la ficha.
Skills: usa spec-driven-dev (y memoria solo para tu memoria personal).
Entrega: tu reporte en .ai-team/reports/<rol>/<TASK-ID>-<rol>[-N].md (incluye «Aprendizajes»).
Al terminar o si te bloqueas: hc send $HC_TERMINAL_ID "<TASK-ID> <fase> lista|bloqueada: <ruta del reporte o motivo>"
```

## Reglas

- Un mensaje = una tarea. Nunca se asignan dos tareas en el mismo mensaje.
- Sin secretos: se citan nombres de variables, no valores.
- Si el agente ya tiene el contexto de una fase anterior de la misma tarea (p. ej. REWORK), basta con indicar el reporte de QA que debe atender.
