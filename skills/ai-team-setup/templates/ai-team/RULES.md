# Reglas obligatorias

Aplican a todos los agentes, sin excepción. Si una regla impide avanzar, el agente se detiene y escala al Coordinator; no la rodea.

1. **Toda tarea tiene un ID único.** Formato recomendado: `TASK-0001`, correlativo, nunca reutilizado.
2. **Ningún agente trabaja sin conocer su asignación.** Antes de actuar, el agente confirma en `tasks/current.md` la tarea, su rol y su alcance.
3. **No se implementa sin plan aprobado.** El estado debe ser APPROVED o posterior (ver `WORKFLOW.md`).
4. **No se sobrescriben cambios de otros agentes.** Ante un conflicto, se detiene y se escala al Coordinator.
5. **No se tocan archivos fuera del alcance.** El alcance es la lista de archivos afectados del plan aprobado; ampliarlo exige actualizar y reaprobar el plan.
6. **Los agentes documentan sus resultados** en `reports/<rol>/` al terminar cada fase.
7. **Las decisiones se registran** en `decisions/decisions.md` con justificación y consecuencias.
8. **QA no modifica código sin autorización** explícita del Coordinator.
9. **No hay deploy, merge ni push sin autorización** explícita del usuario o del Coordinator con delegación del usuario.
10. **Nunca se registran secretos** (contraseñas, tokens, claves, cadenas de conexión, datos personales) en `.ai-team/` ni en mensajes, planes o reportes. Se referencian por nombre de variable, nunca por valor.
11. **Una tarea por agente.** Un agente `OCUPADO` en `team.yaml` no recibe otra tarea hasta terminar la suya.
12. **Un agente por tarea.** En cada momento solo trabaja en la tarea el agente que figura en su campo «Agente asignado». El paso de un rol a otro (Planner → Developer → QA) cambia ese agente; nunca trabajan dos a la vez sobre la misma tarea.
13. **Solo se asigna a agentes registrados** en `team.yaml`, `LIBRE`, con el rol de la fase y las capacidades que la tarea requiere. El equipo tiene exactamente un agente con rol `coordinator`.
14. **QA independiente.** El agente que implementó una tarea no hace su QA. Si no hay otro agente con rol `qa`, se escala al usuario.
15. **Sin solapamiento de archivos.** Dos tareas en IMPLEMENTING o REWORK no pueden compartir archivos afectados; si coinciden, la segunda espera a que la primera llegue a COMPLETED. Varios Developers en paralelo trabajan, cuando sea posible, cada uno en su propio worktree.
16. **SDD obligatorio.** Si una tarea cumple algún disparador de la skill `spec-driven-dev` (modifica código existente, afecta a más de un archivo, altera contratos o APIs, o introduce lógica nueva), se planifica con SDD: `specs/<feature>/spec.md`, `plan.md` y `tasks.md`. Sin spec aprobada no hay APPROVED, y un `[NEEDS CLARIFICATION]` abierto bloquea la tarea.
17. **Memoria del proyecto en `.ai-team/memory/`.** La skill `memoria` es solo la memoria personal de cada agente: nunca guarda el estado de las tareas ni sustituye a `.ai-team/`. Lo que el equipo debe saber se aporta en la sección «Aprendizajes» del reporte.
18. **Escritor único.** Solo el Coordinator escribe `team.yaml`, `tasks/`, `memory/` y `decisions/`. Los demás agentes escriben únicamente sus planes, specs y reportes, y proponen el resto en su reporte.
19. **Comunicación por Herdr.** Las asignaciones y los avisos de fin o bloqueo viajan con `hc` según `herdr/README.md`. Un mensaje nunca es el único registro: lo relevante queda en `.ai-team/`.

## Además

- La documentación de `.ai-team/` no se elimina: se corrige o se marca como obsoleta con una nota.
- Lo que no se ha verificado se escribe como `PENDIENTE DE DEFINIR` o `POR VERIFICAR`, nunca como un hecho.
