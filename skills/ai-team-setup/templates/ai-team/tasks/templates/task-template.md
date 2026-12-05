# <TASK-ID> — <Título>

| Campo | Valor |
|---|---|
| **ID** | TASK-0000 |
| **Título** | |
| **Estado** | CREATED |
| **Prioridad** | Alta / Media / Baja |
| **Rol actual** | Coordinator / Planner / Developer / QA |
| **Capacidades requeridas** | las que debe tener el agente (se comparan con `capacidades` de `team.yaml`) |
| **Agente asignado** | alias de `team.yaml` que trabaja ahora en la tarea (solo uno) |
| **Sesión Herdr** | ID de `hc ls` de ese agente |
| **Plan** | `plans/<TASK-ID>-plan.md` (cuando exista) |
| **Spec** | `specs/<feature>/` si se aplica SDD (regla 16) / No aplica |
| **Origen SDD** | `T00x` de `specs/<feature>/tasks.md` · Tarea de feature: TASK-XXXX / — |
| **Aprobado por** | (al pasar a APPROVED) |
| **Fecha de aprobación** | |
| **Dependencias** | Ninguna / TASK-XXXX |

## Objetivo
Qué debe lograrse y para qué.

## Contexto
Antecedentes, solicitud original y enlaces relevantes (sin secretos).

## Alcance
Qué incluye la tarea.

## Restricciones
Qué no se debe hacer o tocar; límites técnicos o de tiempo.

## Criterios de aceptación
- [ ] Criterio verificable 1
- [ ] Criterio verificable 2

## Archivos afectados
- `ruta/al/archivo` — motivo del cambio

## Pruebas requeridas
- Prueba o validación que demuestra cada criterio.

## Resultado
Se completa al cerrar: qué se entregó, enlaces a plan (`plans/`) y reportes (`reports/`), pendientes.

## Historial de estados
| Fecha | De → A | Agente | Nota |
|---|---|---|---|
| | — → CREATED | Coordinator | |
