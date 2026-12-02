# 07 — Servicios externos y tools

## 1. Agregar un servicio externo

1. **Schema** de la respuesta en `schemas/<sistema>.py`:

```python
class EstudianteSinu(BaseModel):
    model_config = ConfigDict(extra="ignore")
    documento: str
    estado: str
    programa: str | None = None
```

2. **Cliente** en `services/<sistema>.py` usando `core.http`:

```python
"""Cliente HTTP de SINU. Sin decisiones de negocio ni session.state."""

from __future__ import annotations

from ..core.http import request_json, requerir_env
from ..schemas.sinu import EstudianteSinu


async def obtener_estudiante(documento: str) -> EstudianteSinu:
    base_url = requerir_env("SINU_BASE_URL")
    data = await request_json("GET", f"{base_url}/estudiantes/{documento}")
    return EstudianteSinu.model_validate(data)
```

   - Un archivo por sistema externo. Credenciales por variable de entorno con `requerir_env`, leidas en la llamada (no al importar el modulo).
   - Errores con las excepciones de `core.http` (`ServiceError`, `ServiceNotFound`, `ServiceConfigError`); el service **si** puede lanzar.
   - Sin SQL ni drivers de base de datos: solo HTTP (Firestore solo para idempotencia). El CI lo bloquea.

3. **Tool** (si lo usa un LLM o varios pasos) que envuelve el service.
4. **Variables** nuevas en `.env.example` y `deploy.yml` (ver 08).
5. **Tests** con `respx` en `tests/unit/services/test_<sistema>.py`.

## 2. Tools

```python
async def consultar_estudiante_activo(documento: str | None) -> dict:
    """Consulta si el estudiante esta activo. Nunca lanza."""
    if not documento:
        return {"status": "error", "detalle": "sin documento"}
    try:
        est = await obtener_estudiante(documento)
    except ServiceNotFound:
        return {"status": "not_found"}
    except ServiceError as exc:
        return {"status": "error", "detalle": str(exc)}
    return {"status": "success", "data": est.model_dump()}
```

- Devuelven siempre `{"status": ...}` y **nunca** lanzan (el LLM no sabe manejar excepciones).
- Docstring claro: es lo que lee el LLM para decidir usarla.
- Sin PII en el retorno si el LLM no la necesita.

| Ubicacion | Cuando |
|---|---|
| `tools/<tema>.py` | la usan 2+ flujos o el cierre |
| `flows/<flujo>/tools.py` | solo la usa ese flujo (un unico archivo; si crece, probablemente es otro flujo o va a `tools/`) |

## 3. Escrituras externas (side-effects)

- Solo `pipeline/cierre.py` responde, comenta, reasigna o cierra tickets, usando `tools/zoho_actions.py`.
- Toda escritura respeta `ZOHO_WRITE_ENABLED` (si es `false`, retorna `status="skipped"`).
- Toda escritura critica registra progreso en idempotencia (`core/idempotency.py`: `marcar_hecho` / `progreso`) para no duplicarse en reintentos de Pub/Sub.
- Si un flujo necesita otro side-effect externo (p. ej. crear una solicitud en otro sistema), va en una tool con guarda de idempotencia y su flag de habilitacion propio, documentado en un ADR.

## 4. MCP

- Servidores en `config/mcp/servers.yaml` con `${VAR}`; toolsets con `deps.mcp_toolsets(tool_filter)` / `core/integrations/mcp/toolset_factory.py`.
- Filtra siempre las tools expuestas al LLM (`tool_filter`): no entregues al router o a un paso todas las tools del servidor.
