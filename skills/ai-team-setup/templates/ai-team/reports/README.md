# Reportes

Cada rol deja un reporte al terminar su fase, en su carpeta y con su formato:

| Carpeta | Rol | Cuándo |
|---|---|---|
| `planner/` | Planner | Al pasar a PLANNED |
| `developer/` | Developer | Al pasar a REVIEW (y tras cada REWORK) |
| `qa/` | QA | Al emitir veredicto en REVIEW |

Nombre de archivo: `<TASK-ID>-<rol>[-N].md` (por ejemplo `TASK-0001-qa-2.md` para la segunda revisión).

Todo reporte incluye, como mínimo: **tarea, archivos afectados, validaciones, resultados, aprendizajes y pendientes**. Nunca incluye secretos.

Al entregar el reporte, el agente avisa al Coordinator: `hc send $HC_TERMINAL_ID "<TASK-ID> <fase> lista: <ruta del reporte>"` (ver `../herdr/README.md`).
