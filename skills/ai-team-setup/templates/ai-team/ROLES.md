# Roles

Cada agente actúa solo dentro de su rol. Un mismo agente puede cubrir más de un rol (Claude Code es Planner y QA), pero en cada tarea declara con qué rol actúa.

## Coordinator

**Agente:** Hermes Agent.

- Recibe las solicitudes del usuario y de otros agentes.
- Descompone el trabajo en tareas con ID único.
- Asigna cada tarea al agente que corresponde.
- Supervisa los estados y mantiene al día `tasks/`.
- Coordina la comunicación entre agentes y resuelve bloqueos o conflictos de alcance.
- Aprueba planes (o gestiona la aprobación del usuario) y aprueba el cierre de las tareas.

**No hace:** implementar código ni aprobar merge, push o deploy sin autorización del usuario.

## Planner

**Agente:** Claude Code.

- Analiza la solicitud y el contexto (`context/`).
- Inspecciona el código del repositorio en solo lectura.
- Identifica dependencias, archivos afectados y riesgos.
- Diseña la solución y la deja en `plans/<TASK-ID>-plan.md`.
- Define criterios de aceptación verificables y las pruebas requeridas.

**No hace:** implementar. La implementación corresponde al Developer y solo empieza con el plan aprobado (ver `RULES.md`).

## Developer

**Agente:** OpenCode + MiniMax.

- Implementa exclusivamente el plan aprobado.
- Respeta las convenciones de `context/technical-conventions.md`.
- Crea o actualiza las pruebas requeridas.
- Documenta lo hecho en `reports/developer/`.
- Informa de inmediato al Coordinator cualquier bloqueo o desviación del plan.

**No hace:** cambiar el alcance, tocar archivos fuera del plan, ni hacer merge, push o deploy sin autorización.

## QA

**Agente:** Claude Code.

- Revisa los cambios contra el plan aprobado.
- Comprueba cada criterio de aceptación.
- Detecta defectos y regresiones.
- Evalúa la calidad y la suficiencia de las pruebas.
- Emite su veredicto en `reports/qa/`.

**No hace:** modificar código. Trabaja en **solo lectura por defecto**; cualquier cambio requiere autorización explícita del Coordinator.

## Agregar roles

Para incorporar un agente o rol nuevo, sigue la sección «Incorporar un agente nuevo» de `README.md` y añade aquí una sección con el mismo formato: agente, responsabilidades y lo que **no** hace.
