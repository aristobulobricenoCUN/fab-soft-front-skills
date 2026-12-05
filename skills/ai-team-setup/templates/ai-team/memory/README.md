# Memoria compartida del proyecto

Lo que el equipo aprendió sobre **este proyecto** y que cualquier agente (o persona) debe saber antes de trabajar: trampas, convenciones no escritas, comandos que funcionan, términos del dominio. Es la memoria común del equipo; está versionada en git y la leen todos los agentes al empezar cada tarea.

## Qué va aquí y qué no

| Aquí (`memory/`) | En otro lugar |
|---|---|
| Lecciones y trampas del proyecto (`lessons.md`) | Estado de tareas → `tasks/` |
| Glosario del dominio (`glossary.md`, si hace falta) | Decisiones con justificación → `decisions/` |
| Comandos o pasos que funcionaron | Convenciones formales → `context/technical-conventions.md` |
| | Preferencias o datos de una persona → memoria personal del agente (skill `memoria`), **nunca aquí** |
| | Secretos → nunca, en ningún archivo |

## Cómo se alimenta (escritor único)

1. Cada agente anota lo aprendido en la sección **«Aprendizajes»** de su reporte (`reports/<rol>/`).
2. Al cerrar la tarea (COMPLETED), el Coordinator consolida esos aprendizajes aquí. Así nunca escriben dos agentes a la vez (regla 18 de `../RULES.md`).
3. Las entradas no se borran. Si una deja de ser cierta, se marca **OBSOLETA (fecha, motivo)** y se añade la correcta.

## Formato de entrada

```markdown
### <YYYY-MM-DD> · <TASK-ID> · <tema corto>
- **Aprendizaje:** qué hay que saber, en una o dos frases.
- **Evidencia:** archivo, comando o reporte que lo sustenta.
- **Origen:** <alias del agente> (consolidado por el Coordinator)
```

## Relación con la skill `memoria`

La skill `memoria` es la memoria **personal** de cada agente (preferencias del usuario, contexto propio) y depende de un servidor MCP de memoria configurado en esa herramienta. No sustituye a esta carpeta: lo que el resto del equipo necesita saber se escribe aquí (regla 17).
