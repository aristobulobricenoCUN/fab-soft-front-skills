# 05 — Capas y regla de dependencias

```
pipeline / flows  ─▶  tools  ─▶  services  ─▶  schemas
        └──────────────┴──────────┴──────────▶  core
```

## 1. Lo que valida `tests/unit/test_arquitectura.py`

```python
PROHIBIDO = {
    "core": {"services", "tools", "flows", "pipeline", "schemas"},
    "schemas": {"core", "services", "tools", "flows", "pipeline"},
    "services": {"tools", "flows", "pipeline"},
    "tools": {"flows", "pipeline"},
}
```

Ademas:
- Un flujo no importa otro flujo (`flows/a/...` → `flows/b/...` falla).
- Toda carpeta de `flows/` que no empiece por `_` tiene `flow.py`, y `flows/` no esta vacio.

El test analiza los `ImportFrom` con AST para cada `agents/*/` con `agent.py`. **Nunca** lo relajes ni agregues excepciones: si falla, mueve el codigo.

## 2. Reglas que el test NO cubre (cumplirlas igual)

| Regla | Por que |
|---|---|
| `flows` no importa `pipeline` | el flujo no conoce al router ni al cierre |
| `pipeline` solo importa `flows` via `flows/__init__` (`build_flows`) | el router no depende de flujos concretos |
| `services` no lee ni escribe `session.state` | un service es un cliente HTTP puro |
| `schemas` sin logica | solo modelos Pydantic |
| `core` sin negocio | se extraera como libreria `cun-adk-core` |
| Ningun modulo usa `httpx`/`requests` fuera de `core/http.py` | todo HTTP pasa por `request_json` |

## 3. Donde poner codigo compartido

| Lo comparten... | Y es... | Va en |
|---|---|---|
| 2+ flujos | acceso a un sistema externo | `services/<sistema>.py` |
| 2+ flujos o flujo + cierre | accion de negocio / tool para LLM | `tools/<tema>.py` |
| todo el agente | infraestructura sin negocio (logs, http, pii, state, guards) | `core/` |
| 1 flujo | tool para su LLM | `flows/<flujo>/tools.py` |
| 1 flujo | logica de un paso | el archivo del paso |
| 2+ capas | modelo de datos | `schemas/<tema>.py` |

## 4. Imports

- Dentro del agente: **relativos** (`from ...core.deps import AgentDependencies`, `from ....schemas.flujo import ResultadoFlujo`). Asi renombrar la carpeta del agente no rompe nada. `TID252` esta ignorado en ruff a proposito.
- En tests: **absolutos** (`from <agente>.flows.<flujo>.steps.<paso> import build_<paso>`), funciona porque pytest usa `pythonpath=["agents"]`.
- Todo modulo empieza con docstring y `from __future__ import annotations`.
- Orden: stdlib → terceros (`google.adk`, `pydantic`) → relativos del agente (ruff `I` lo ordena).
