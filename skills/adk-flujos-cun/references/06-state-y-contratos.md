# 06 — `session.state` y contratos

## 1. Todo dato entre pasos va por el state

- `AgentTool` copia el state al flujo pero **no** el historial de conversacion. Un paso no "ve" lo que dijo otro paso salvo que este en el state.
- Gates escriben con `Veredicto.pasa(state_ok=...)`; LlmAgent con `output_key`; tools con `tool_context.state[...]`.
- Prompts leen con `{clave?}`.

## 2. Claves: siempre constantes

| Ambito | Archivo | Ejemplos |
|---|---|---|
| Global (pipeline, cierre, varios flujos) | `core/state.py` | `TICKET`, `FLUJO_DETENIDO`, `MOTIVO_DETENCION`, `REQUIERE_REVISION`, `NOTA_REVISION`, `INTERPRETACION`, `RESULTADO_FLUJO`, `CIERRE` |
| Propia de un flujo | `flows/<flujo>/keys.py` | `SOLICITANTE = "solicitante"` |

```python
from ....core import state as st
from .. import keys

ticket = state.get(st.TICKET) or {}
```

Prohibido `state["solicitante"]` con string suelto: un typo no falla, lee `None` y el flujo sigue mal.

Valores de clave en `snake_case` y unicos en todo el agente (dos flujos no pueden reutilizar el mismo valor con distinto significado; prefija si hace falta: `"devolucion_saldo"`).

Si una clave de un flujo empieza a usarse en otro flujo o en el cierre, sube a `core/state.py`.

## 3. Contrato flujo → cierre: `ResultadoFlujo`

```python
class ResultadoFlujo(BaseModel):
    model_config = ConfigDict(extra="ignore")
    plantilla: str       # archivo de templates/ sin .html
    mensaje: str         # texto para el estudiante
    cerrar_ticket: bool = True
```

- Es el **unico** contrato entre un flujo y `pipeline/cierre.py`. El cierre no conoce los flujos.
- Fija `cerrar_ticket` **explicitamente** en el prompt o el gate: el default del schema es `True`, pero `RESPUESTA_POR_DEFECTO` y el ejemplo usan `False`. Olvidarlo cierra tickets sin querer.
- `plantilla` debe existir en `templates/`.
- Si un flujo necesita algo que `ResultadoFlujo` no expresa (p. ej. reasignar), extiende el schema con un campo opcional y el cierre, con ADR; no escribas en Zoho desde el flujo.

## 4. Documenta cada paso

En el docstring del paso (o del `flow.py`):

```
Lee:        ticket_context, solicitante
Escribe:    saldo_estudiante
Detiene:    SALDO_NO_ENCONTRADO (revisar=True)
Side-effects: ninguno  (consulta GET a SINU)
```

Esto permite verificar que ningun paso lee una clave que nadie escribe.
