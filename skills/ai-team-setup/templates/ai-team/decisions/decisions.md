# Registro de decisiones

Cada decisión relevante (técnica, de proceso o de alcance) se añade al final con el siguiente formato. No se borran decisiones: si una se revierte, se registra una nueva que la reemplaza y se marca la anterior como **Reemplazada por DEC-XXXX**.

```markdown
## DEC-0000 · <Título>
- **Fecha:**
- **Tarea relacionada:** TASK-XXXX / ninguna
- **Decidido por:**
- **Estado:** VIGENTE | REEMPLAZADA POR DEC-XXXX
- **Contexto:** qué problema o pregunta la motivó.
- **Decisión:** qué se decidió.
- **Justificación:** por qué; alternativas consideradas.
- **Consecuencias:** qué implica, qué cambia, riesgos asumidos.
```

---

## DEC-0001 · Adopción de `.ai-team/` como memoria compartida
- **Fecha:** {{FECHA}}
- **Tarea relacionada:** ninguna
- **Decidido por:** PENDIENTE DE DEFINIR
- **Estado:** VIGENTE
- **Contexto:** varios agentes colaboran sobre el repositorio y necesitan una fuente común de tareas, planes y decisiones.
- **Decisión:** usar `.ai-team/` con la estructura y reglas definidas en `README.md` y `RULES.md`.
- **Justificación:** documentación versionada junto al código, legible por personas y por agentes.
- **Consecuencias:** todos los agentes deben leer y actualizar `.ai-team/` según `WORKFLOW.md`.
