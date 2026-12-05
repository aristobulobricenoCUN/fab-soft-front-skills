# Planes

Un archivo por tarea: `<TASK-ID>-plan.md` (por ejemplo `TASK-0001-plan.md`). Los escribe el Planner durante PLANNING; tras la aprobación solo se modifican con una nueva aprobación, dejando constancia del cambio.

**Con SDD** (regla 16): el contenido vive en `specs/<feature>/` (`spec.md`, `plan.md`, `tasks.md`, `contracts/`), generado con la skill `spec-driven-dev`. El archivo de aquí es solo un resumen con enlaces: estado del plan, ruta de la spec, archivos afectados y riesgos principales. No dupliques la spec.

**Sin SDD:** usa el formato completo de abajo.

## Formato

```markdown
# Plan — <TASK-ID> <Título>

- Autor: <alias del Planner> · Fecha:
- Estado del plan: BORRADOR | PROPUESTO | APROBADO (fecha, por quién) | RECHAZADO
- Spec SDD: `specs/<feature>/` | No aplica (motivo: ningún disparador de `spec-driven-dev`)

## Análisis
## Dependencias
## Diseño de la solución
## Archivos afectados
| Archivo | Acción (crear/modificar) | Motivo |
## Riesgos
## Criterios de aceptación
## Pruebas requeridas
## Fuera de alcance
```
