# Reportes de QA

Nombre: `<TASK-ID>-qa[-N].md`

```markdown
# Reporte QA — <TASK-ID>

- Fecha:
- Modo: solo lectura (o: con autorización de <quién> para <qué>)

## Tarea
Qué se revisó y contra qué plan.

## Archivos afectados
Archivos revisados.

## Validaciones
| Criterio de aceptación | Cumple (sí/no) | Evidencia |

Pruebas ejecutadas o evaluadas y su resultado.

## Resultados
- Defectos encontrados (severidad, archivo, descripción, cómo reproducir).
- Regresiones detectadas.
- Evaluación de las pruebas.
- **Veredicto:** APROBADO | REQUIERE RETRABAJO

## Aprendizajes
Lo que el equipo debería saber de este proyecto (trampas, comandos, convenciones no escritas). El Coordinator lo consolida en `memory/lessons.md`. Sin secretos ni datos personales.

## Pendientes
Lo que no se pudo verificar y por qué.
```
