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

## Además

- La documentación de `.ai-team/` no se elimina: se corrige o se marca como obsoleta con una nota.
- Lo que no se ha verificado se escribe como `PENDIENTE DE DEFINIR` o `POR VERIFICAR`, nunca como un hecho.
