# 11 — Checklist de revision (DoD / PR)

Ejecuta primero:

```bash
python <ruta-skill>/scripts/auditar_proyecto.py .
```

## Identidad del proyecto
- [ ] El agente no se llama `agente_ejemplo`; `ROOT_AGENT_NAME`, `known-first-party`, `IMAGE_NAME`, tests y docs usan el nombre real.
- [ ] No queda `flows/consulta_estudiante/` con la descripcion de la plantilla.
- [ ] Un solo agente en `agents/`.

## Flujos
- [ ] Cada flujo nuevo paso el test de independencia (respuesta escrita en `flow.py` o el PR).
- [ ] La raiz de cada `flows/<flujo>/` solo tiene `__init__.py`, `flow.py`, `keys.py`, `tools.py`, `steps/`, `prompts/`.
- [ ] `steps/` tiene ≤ 6 pasos, o existe ADR que nombra el flujo.
- [ ] `name="flujo_<flujo>"` y `description` especifica y excluyente respecto a los demas flujos.
- [ ] Registrado en `flows/__init__.py → FLOW_BUILDERS`.
- [ ] Ningun flujo importa otro flujo ni `pipeline`.

## Pasos
- [ ] Un archivo por paso, `build_<paso>`, `name` igual al archivo.
- [ ] Decisiones en gates (`PasoGate`); LLM solo para clasificar/extraer/redactar.
- [ ] Pasos LLM: `deps.model`, `cargar_prompt`, `include_contents="none"`, `output_schema` + `output_key`, `guard_flujo_detenido` + `**LLM_CALLBACKS`.
- [ ] Cada paso LLM tiene su `prompts/<paso>.md`.
- [ ] El ultimo paso deja `RESULTADO_FLUJO` con `cerrar_ticket` explicito o detiene.

## State y capas
- [ ] Claves como constantes (`keys.py` / `core/state.py`); sin strings sueltos.
- [ ] HTTP solo via `services/` + `core.http.request_json`; tools devuelven `{"status": ...}` y no lanzan.
- [ ] Solo `pipeline/cierre.py` escribe en Zoho; escrituras con `ZOHO_WRITE_ENABLED` e idempotencia.
- [ ] Sin PII en logs, sin `print`/`breakpoint`/SQL/credenciales.

## Configuracion
- [ ] Variables nuevas en `.env.example`, `deploy.yml` (`EV_X` + `X=${EV_X}`) y environment de GitHub.
- [ ] Dependencias nuevas justificadas y pineadas con `==`.
- [ ] `examples/ticket_<flujo>.json` para probar el flujo en `adk web`.

## Tests y gate de cierre
- [ ] `tests/unit/flows/<flujo>/` con `test_flow.py` y un `test_<paso>.py` por paso.
- [ ] Sin asserts sobre texto del LLM; caso de eval por flujo.
- [ ] `pytest --cov=agents --cov-fail-under=80` verde (incluye `test_arquitectura`).
- [ ] `ruff check . && ruff format --check .` verde.
- [ ] `python scripts/check_env_vars.py .github/workflows/deploy.yml` verde.
- [ ] Auditoria sin `ERROR`.
- [ ] `AGENTS.md`/`README.md`/`CHANGELOG.md` actualizados si cambio la estructura; ADR si se tomo una decision de arquitectura.
