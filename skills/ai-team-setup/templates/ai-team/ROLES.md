# Roles

Los roles describen funciones, no herramientas. Qué agentes cubren cada rol se define en [`team.yaml`](team.yaml) (ver [`TEAM.md`](TEAM.md)): puede haber varios agentes por rol y un agente puede cubrir varios roles, pero en cada tarea declara con qué rol actúa y nunca hace QA de lo que implementó.

## Coordinator

**Agente:** el único de `team.yaml` con rol `coordinator`.

- Recibe las solicitudes del usuario y de otros agentes.
- Descompone el trabajo en tareas con ID único.
- Asigna cada tarea a un agente libre con el rol y las capacidades que pide, según «Asignación y despacho» de `WORKFLOW.md`.
- Mantiene al día `estado`, `tarea_actual` y `direccion_herdr` de cada agente en `team.yaml`.
- Lanza a los agentes y les habla con Herdr (`herdr/README.md`); nunca deja una asignación solo en un mensaje.
- Es el único que escribe `team.yaml`, `tasks/`, `memory/` y `decisions/` (regla 18); consolida los «Aprendizajes» de los reportes en `memory/`.
- Supervisa los estados y mantiene al día `tasks/`.
- Coordina la comunicación entre agentes y resuelve bloqueos o conflictos de alcance.
- Aprueba planes (o gestiona la aprobación del usuario) y aprueba el cierre de las tareas.

**No hace:** implementar código ni aprobar merge, push o deploy sin autorización del usuario.

## Planner

**Agentes:** los de `team.yaml` con este rol.

- Analiza la solicitud y el contexto (`context/`).
- Inspecciona el código del repositorio en solo lectura.
- Identifica dependencias, archivos afectados y riesgos.
- Aplica la skill `spec-driven-dev` cuando la tarea cumple algún disparador (regla 16): `specs/<feature>/spec.md`, `plan.md`, `tasks.md` y `contracts/`; en `plans/<TASK-ID>-plan.md` deja el resumen con enlaces. Sin SDD, diseña la solución directamente en `plans/<TASK-ID>-plan.md`.
- Marca las dudas con `[NEEDS CLARIFICATION]` y las escala; no las resuelve inventando.
- Define criterios de aceptación verificables y las pruebas requeridas.

**No hace:** implementar. La implementación corresponde al Developer y solo empieza con el plan aprobado (ver `RULES.md`).

## Developer

**Agentes:** los de `team.yaml` con este rol.

- Implementa exclusivamente el plan aprobado (y las tareas SDD asignadas), con contratos y pruebas antes del código final.
- Respeta las convenciones de `context/technical-conventions.md`.
- Crea o actualiza las pruebas requeridas.
- Documenta lo hecho en `reports/developer/`.
- Informa de inmediato al Coordinator cualquier bloqueo o desviación del plan.

**No hace:** cambiar el alcance, tocar archivos fuera del plan, ni hacer merge, push o deploy sin autorización.

## QA

**Agentes:** los de `team.yaml` con este rol.

- Revisa los cambios contra el plan aprobado.
- Comprueba cada criterio de aceptación (de `spec.md` si hay SDD) y el gate de ejecución de `spec-driven-dev`.
- Detecta defectos y regresiones.
- Evalúa la calidad y la suficiencia de las pruebas.
- Emite su veredicto en `reports/qa/`.

**No hace:** modificar código. Trabaja en **solo lectura por defecto**; cualquier cambio requiere autorización explícita del Coordinator.

## Agregar roles

1. Añade aquí una sección con el mismo formato: agentes, responsabilidades y lo que **no** hace.
2. Indica en `WORKFLOW.md` en qué fase actúa el rol nuevo, para que el Coordinator sepa cuándo asignarlo.
3. Asigna el rol a uno o más agentes en `team.yaml` y registra la decisión en `decisions/decisions.md`.

Para incorporar un **agente** a un rol que ya existe basta con su entrada en `team.yaml` (ver `TEAM.md`).
