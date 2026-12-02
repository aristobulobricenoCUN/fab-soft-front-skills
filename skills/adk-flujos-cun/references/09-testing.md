# 09 — Testing

## 1. Estructura espejo

```
tests/
├── conftest.py                 run_agent, TICKET_BASE, fixtures (ticket_context, zoho_env...)
├── unit/
│   ├── test_agent.py           el root_agent se construye y registra los flujos
│   ├── test_arquitectura.py    regla de dependencias + cada flujo tiene flow.py (NO tocar)
│   ├── core/  pipeline/  tools/  services/
│   └── flows/
│       └── <flujo>/
│           ├── __init__.py
│           ├── test_flow.py          name, description no vacia, orden de pasos
│           └── test_<paso>.py        uno por paso
└── integration/                (opcional, contra servicios reales, fuera del CI por defecto)
```

Cada flujo nuevo trae su carpeta `tests/unit/flows/<flujo>/` en el mismo PR.

## 2. Patron de tests de un gate (minimo 3-4 casos)

```python
from <agente>.core import state as st
from <agente>.flows.<flujo> import keys
from <agente>.flows.<flujo>.steps.validar_x import build_validar_x
from tests.conftest import run_agent


async def test_pasa_y_escribe_state(ticket_context):
    veredicto = await build_validar_x().validar({st.TICKET: ticket_context})
    assert veredicto.ok
    assert keys.X in veredicto.state_ok


async def test_detiene_con_motivo(ticket_context):
    ticket_context["email"] = ""
    veredicto = await build_validar_x().validar({st.TICKET: ticket_context})
    assert not veredicto.ok and veredicto.motivo == "SIN_EMAIL"


async def test_como_agente_marca_flujo_detenido(ticket_context):
    ticket_context["email"] = ""
    _, state = await run_agent(build_validar_x(), state={st.TICKET: ticket_context})
    assert state[st.FLUJO_DETENIDO] is True


async def test_se_omite_si_ya_estaba_detenido(ticket_context):
    _, state = await run_agent(
        build_validar_x(),
        state={st.TICKET: ticket_context, st.FLUJO_DETENIDO: True, st.MOTIVO_DETENCION: "X"},
    )
    assert keys.X not in state
```

## 3. Pasos LLM

- Test **estructural**: `name`, `output_key`, `output_schema`, `include_contents == "none"`, `guard_flujo_detenido` en `before_agent_callback`, el prompt se carga y contiene las claves `{...?}` esperadas.
- **Nunca** afirmes el contenido de una respuesta del LLM (no determinista). El comportamiento se valida con `agents-cli eval` y un caso en el evalset por flujo (skill `google-agents-cli-eval`).

## 4. Services y tools

- HTTP mockeado con `respx`; nada de llamadas reales en `unit/`.
- Tools: un test por cada `status` posible (`success`, `not_found`, `error`) y que nunca lancen.
- Escrituras: verificar `status="skipped"` con `ZOHO_WRITE_ENABLED=false` (conftest lo fuerza).

## 5. Gate

```bash
pytest --cov=agents --cov-fail-under=80
```

Cobertura minima 80 % (la exige el CI). Tests deterministas: sin red, sin reloj real, sin aleatoriedad sin semilla.
