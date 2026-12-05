# Equipo de agentes

El equipo puede tener **tantos agentes como haga falta**. Quién existe, qué hace cada uno y si está libre se registra **solo** en [`team.yaml`](team.yaml); este documento explica cómo leerlo y mantenerlo. Los roles (qué se espera de cada función) están en [`ROLES.md`](ROLES.md).

## Campos de cada agente

| Campo | Qué es | Quién lo define |
|---|---|---|
| `alias` | Nombre fijo y único (p. ej. `dev-opencode-1`). Es también su nombre en Herdr (`hc run --name <alias>`): solo `a-z 0-9 - _`, máx. 32. El Coordinator asigna por alias. | Dev |
| `herramienta` | Programa del agente: columna AGENT de `hc ls` (`hermes`, `claude-code`, `opencode`…). | Dev / detección |
| `modelo` | Modelo que usa (p. ej. MiniMax). | Dev |
| `plantilla_hc` | Plantilla de Herdr (o CLI) con la que el Coordinator lo lanza: `hc run --bg --name <alias> <plantilla_hc> "…"`. Ver `herdr/templates/`. `null` si lo abre el dev. | Dev |
| `direccion_herdr` | Dirección actual en `hc ls` (p. ej. `t1r`). Informativa: cambia al reabrir; se actualiza aquí. | Detección / Coordinator |
| `skills` | Skills que el agente debe tener disponibles (por defecto `spec-driven-dev` y `memoria`). | Dev |
| `roles` | Uno o varios roles de `ROLES.md`. | Dev |
| `capacidades` | Qué sabe hacer **en este proyecto**, concreto y verificable. El Coordinator elige agente según esto. | Dev |
| `restricciones` | Lo que no debe hacer aunque su rol lo permita. | Dev |
| `estado` | `LIBRE`, `OCUPADO` o `NO_DISPONIBLE`. | Coordinator |
| `tarea_actual` | `TASK-XXXX` mientras está `OCUPADO`; `null` si no. | Coordinator |

## Estados de un agente

- **LIBRE:** puede recibir una tarea.
- **OCUPADO:** tiene exactamente una tarea (`tarea_actual`). No recibe otra hasta terminar (regla 11 de `RULES.md`).
- **NO_DISPONIBLE:** su sesión no existe o se retiró del equipo. No recibe tareas.

## Reglas clave

- Una tarea por agente y un agente por tarea, a la vez (reglas 11 y 12 de `RULES.md`).
- Exactamente un agente con rol `coordinator`.
- El agente que implementa una tarea no hace su QA (regla 14).
- El reparto de trabajo sigue «Asignación y despacho» de [`WORKFLOW.md`](WORKFLOW.md).

## Añadir, cambiar o retirar un agente

1. **Añadir:** agrega una entrada en `team.yaml` con todos los campos (el dev define roles y capacidades) y `estado: LIBRE`.
2. **Cambiar** roles o capacidades: edita su entrada; solo afecta a asignaciones futuras.
3. **Retirar:** pon `estado: NO_DISPONIBLE` y añade la restricción «retirado <fecha>». No borres la entrada: el historial de tareas la referencia.
4. Registra el cambio en `decisions/decisions.md` y actualiza `actualizado:` en `team.yaml`.
5. Si la terminal de Herdr cambió de dirección, basta con actualizar `direccion_herdr` (no es una decisión).

Para ver las sesiones actuales: `hc ls` (columnas ID, AGENT, WHERE `<proyecto> / <etiqueta>`, STATUS). Cómo se lanzan y se les habla: `herdr/README.md`.

Solo el Coordinator escribe `team.yaml` (regla 18); los demás agentes lo leen.
