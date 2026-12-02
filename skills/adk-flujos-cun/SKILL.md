---
name: adk-flujos-cun
description: Patron de desarrollo de la plantilla adk-starter-template de la Fabrica de Software CUN (Google ADK, arquitectura por flujos). Usala al crear, extender, revisar o refactorizar un agente ADK derivado de la plantilla - agregar un flujo, un paso (gate o LlmAgent), un servicio externo o una tool, renombrar el agente por defecto agente_ejemplo o el flujo consulta_estudiante, decidir si algo es un flujo nuevo o un paso, o auditar la estructura de agents/<agente>/flows/. Garantiza vertical slices por flujo, regla de dependencias entre capas y escalabilidad del proyecto.
license: MIT
---

# Skill: patron por flujos de la plantilla ADK CUN

## Proposito y precedencia

Esta skill obliga a que todo agente creado desde `adk-starter-template` conserve su arquitectura:

```
Pub/Sub ──▶ PipelineGuard (lock de idempotencia)
              └─ pipeline (SequentialAgent)
                   1. ingesta   Python  normaliza el ticket, reclama el lock
                   2. router    LLM     ejecuta el flujo que aplica (AgentTool)
                   3. cierre    Python  unico que escribe en Zoho
```

Cada flujo es un **vertical slice**: `agents/<agente>/flows/<flujo>/` con su `flow.py`, sus pasos, sus prompts y sus claves de state.

Precedencia:
- **Procedimiento** (scaffold, eval, deploy, publish): manda `google-adk-cun` + suite `google-agents-cli-*`.
- **Arquitectura del proyecto**: manda el `AGENTS.md` del propio proyecto y sus ADR en `docs/adr/`. Esta skill los resume y endurece; si un ADR del proyecto decide otra cosa explicitamente, se respeta el ADR.
- Cirugia: toca solo lo que la peticion nombra. No cambies el modelo (`AGENT_MODEL`) si nadie lo pidio.

## Primera accion obligatoria (deteccion)

Antes de escribir codigo en un proyecto ADK:

1. Lee `AGENTS.md`, `CLAUDE.md` y `docs/adr/*.md` del proyecto.
2. Lista `agents/*/` y `agents/<agente>/flows/*/`.
3. Ejecuta la auditoria de solo lectura y reporta los hallazgos al usuario:

```bash
python <ruta-skill>/scripts/auditar_proyecto.py <raiz-del-proyecto>
```

4. Si hay hallazgos `ERROR`, informalos **antes** de implementar lo pedido y propon la correccion (no la apliques sin confirmacion si afecta archivos fuera de la peticion).
5. Si la auditoria reporta `patron-previo` (agente sin `orchestrator.py` ni `flows/`, p. ej. la plantilla antigua con `subagents/`): el proyecto no deriva de esta plantilla. No fuerces la estructura: declara la no conformidad, sigue `google-adk-cun` para ese proyecto y migra al patron por flujos solo si el usuario lo pide.

## Regla 1 — Renombrar la plantilla (siempre sugerir)

`agente_ejemplo` es el nombre por defecto de la plantilla y `consulta_estudiante` el flujo de ejemplo. Ningun proyecto real debe conservarlos.

Si detectas cualquiera de estas senales:
- carpeta `agents/agente_ejemplo/`
- `ROOT_AGENT_NAME = "agente_ejemplo"` en `orchestrator.py`
- `IMAGE_NAME: adk-agente-ejemplo` en `.github/workflows/deploy.yml`
- `flows/consulta_estudiante/` con la `description` de la plantilla ("Flujo por defecto de la plantilla...")

entonces DEBES, en tu primera respuesta:
1. Advertir que el proyecto conserva el nombre por defecto.
2. Proponer 2–3 nombres derivados del proyecto: del nombre del repo (`agent-saldos-a-favor` → `saldos_a_favor`), del proceso de negocio o del `README`. Formato: `snake_case`, ASCII, sin prefijo `agente_`, sin `ejemplo`, `test`, `demo`, `nuevo`, `v2`.
3. Para el flujo de ejemplo, proponer un nombre por **tipo de solicitud** (`solicitud_devolucion`, `consulta_saldo`), nunca generico (`consulta`, `flujo1`, `general`).
4. No renombrar sin confirmacion. Al aplicarlo, seguir el checklist completo de [02-renombrar-plantilla.md](references/02-renombrar-plantilla.md) (son ~20 archivos, incluye tests, `pyproject.toml`, `deploy.yml` y la coleccion Firestore `<agente>_idempotency`).

## Regla 2 — Un flujo = un tipo de solicitud = una carpeta

La raiz de `flows/<flujo>/` tiene una **anatomia cerrada**. Solo se permite:

```
flows/<flujo>/
├── __init__.py        docstring del flujo
├── flow.py            build_flow(deps) -> SequentialAgent(name="flujo_<flujo>")
├── keys.py            claves de state propias del flujo
├── tools.py           (opcional) tools usadas solo por este flujo
├── steps/             un archivo por paso: <verbo>_<objeto>.py
└── prompts/           un .md por paso LLM, mismo nombre que el paso
```

Prohibido:
- Cualquier otro `.py` en la raiz del flujo (`helpers.py`, `utils.py`, `consulta_notas.py`, `flujo2.py`...).
- Subcarpetas distintas de `steps/` y `prompts/` (`flows/<flujo>/flows/`, `flows/<flujo>/subflujos/`, `services/` dentro del flujo).
- Flujos anidados: un `SequentialAgent` de flujo dentro de otro flujo.
- Que un flujo importe de otro flujo. Lo compartido sube a `tools/` (si lo usa un LLM o es accion de negocio reutilizable) o `core/` (infraestructura sin negocio).

Detalle y ejemplos en [03-flujos-anatomia-e-independencia.md](references/03-flujos-anatomia-e-independencia.md).

## Regla 3 — Test de independencia antes de agregar codigo a un flujo existente

Antes de anadir un paso o un archivo a un flujo existente, responde estas preguntas. **Si una sola es "si", es un flujo nuevo** (`flows/<nuevo_flujo>/` registrado en `FLOW_BUILDERS`):

1. ¿El router lo elegiria con una `description` distinta (otro tipo de solicitud del estudiante)?
2. ¿Termina en un `ResultadoFlujo` distinto (otra plantilla, otra decision de `cerrar_ticket`)?
3. ¿Comparte menos de la mitad de los pasos con el flujo actual?
4. ¿Necesita una rama con 2 o mas pasos que solo se ejecutan en ese caso?
5. ¿Consume servicios externos que el resto del flujo no usa?

Deja la respuesta escrita (en el docstring de `flow.py` o en el PR). Nunca "metas" un caso nuevo en el flujo que ya existe solo porque es el unico que hay.

## Regla 4 — Maximo 6 pasos por flujo

- Un paso = un archivo en `steps/` = una funcion `build_<paso>` = un `name` de agente.
- Si `steps/` supera **6 pasos**: aplica el test de independencia y divide; si de verdad no se puede dividir, justificalo en un ADR (`docs/adr/NNNN-<tema>.md`) que nombre el flujo.
- Un paso con mas de ~150 lineas o mas de una responsabilidad se parte en dos pasos, o su logica sube a `services/`/`tools/`.

## Regla 5 — Capas y dependencias

```
pipeline / flows  ─▶  tools  ─▶  services  ─▶  schemas
        └──────────────┴──────────┴──────────▶  core
```

- `core` no importa `services`, `tools`, `flows`, `pipeline` ni `schemas`.
- `schemas` no importa nada del agente salvo otros schemas.
- `services` no importa `tools`, `flows` ni `pipeline`.
- `tools` no importa `flows` ni `pipeline`.
- `flows` no importa `pipeline`; `pipeline` solo conoce los flujos via `flows/__init__.build_flows`.
- Imports **relativos** dentro del agente (`from ....core.gates import PasoGate`). Tests con imports absolutos (`from <agente>.flows...`).
- Nunca relajes `tests/unit/test_arquitectura.py`: si falla, mueve el codigo a la capa correcta.

Detalle en [05-capas-y-dependencias.md](references/05-capas-y-dependencias.md).

## Regla 6 — Decide en Python, redacta con el LLM

- Validaciones, montos, estados, fechas y ramas van en **gates deterministas** (`core.gates.PasoGate`). El LLM solo clasifica, extrae de texto libre y redacta.
- Todo dato entre pasos viaja por `session.state` con constantes (`core/state.py` o `flows/<flujo>/keys.py`). `AgentTool` no pasa el historial al flujo.
- El ultimo paso del flujo deja `state[RESULTADO_FLUJO]` (`schemas.flujo.ResultadoFlujo`, con `cerrar_ticket` explicito) o detiene con `Veredicto.detiene(...)`.
- Solo `pipeline/cierre.py` escribe en Zoho. Un flujo nunca responde, comenta, reasigna ni cierra tickets.
- Detener: `Veredicto.detiene("CODIGO", detalle, comentario=...)` en gates; `delta_detener(...)` desde tools. Todo paso posterior lleva `guard_flujo_detenido` primero.

Detalle en [04-pasos-gates-y-llm.md](references/04-pasos-gates-y-llm.md) y [06-state-y-contratos.md](references/06-state-y-contratos.md).

## Nombrado

| Elemento | Convencion | Ejemplo |
|---|---|---|
| Carpeta del agente | snake_case del proceso | `saldos_a_favor` |
| Flujo | snake_case por tipo de solicitud | `solicitud_devolucion` |
| `name` del flujo | `flujo_<flujo>` | `flujo_solicitud_devolucion` |
| Paso (archivo y `name`) | `<verbo>_<objeto>` | `validar_estudiante.py` / `"validar_estudiante"` |
| Factory | `build_<paso>()` o `build_<paso>(deps)`; `build_flow(deps)` en `flow.py` | `build_validar_estudiante` |
| Gate | PascalCase en espanol | `ValidarEstudiante(PasoGate)` |
| Prompt | `prompts/<paso>.md` | `prompts/redactar_respuesta.md` |
| Claves de state | constante UPPER, valor snake_case | `SALDO = "saldo_estudiante"` |
| Motivo de detencion | UPPER_SNAKE | `ESTUDIANTE_INACTIVO` |
| Logs | logger `"adk.pipeline"`, marcadores `PIPELINE_*` con `clave=valor` | `PIPELINE_GATE agent=... ok=...` |
| Servicio | `services/<sistema>.py` + `schemas/<sistema>.py` | `services/sinu.py` |

Identificadores de negocio en espanol; nombres tecnicos de ADK en ingles.

## Flujos de trabajo

| Tarea | Pasos | Reference |
|---|---|---|
| Renombrar plantilla | proponer nombre → confirmar → checklist completo → grep = 0 → `pytest` | [02](references/02-renombrar-plantilla.md) |
| Agregar flujo | test de independencia → copiar anatomia → `name` + `description` → pasos → registrar en `FLOW_BUILDERS` → tests espejo | [03](references/03-flujos-anatomia-e-independencia.md) |
| Agregar paso | test de independencia → contar pasos (≤ 6) → gate o LlmAgent → prompt → orden en `flow.py` → tests | [04](references/04-pasos-gates-y-llm.md) |
| Agregar servicio externo | schema → service con `request_json` → tool si lo usa un LLM → variables en 3 sitios | [07](references/07-servicios-y-tools.md), [08](references/08-configuracion-y-despliegue.md) |
| Revisar PR / auditar | auditoria → checklist | [11](references/11-checklist-revision.md) |

## Gate de cierre (antes de dar por terminado)

```bash
pytest                                              # incluye test_arquitectura
pytest --cov=agents --cov-fail-under=80
ruff check . && ruff format --check .
python scripts/check_env_vars.py .github/workflows/deploy.yml
python <ruta-skill>/scripts/auditar_proyecto.py .   # sin ERROR
```

El comportamiento del LLM se valida con `agents-cli eval` (skill `google-agents-cli-eval`), nunca con asserts sobre el texto generado.

## Indice de references

| Archivo | Cargalo cuando... |
|---|---|
| [01-estructura-proyecto.md](references/01-estructura-proyecto.md) | necesites ubicar donde va algo |
| [02-renombrar-plantilla.md](references/02-renombrar-plantilla.md) | el proyecto aun se llama `agente_ejemplo` o tiene `consulta_estudiante` |
| [03-flujos-anatomia-e-independencia.md](references/03-flujos-anatomia-e-independencia.md) | crees, dividas o revises un flujo |
| [04-pasos-gates-y-llm.md](references/04-pasos-gates-y-llm.md) | implementes un paso |
| [05-capas-y-dependencias.md](references/05-capas-y-dependencias.md) | dudes donde poner codigo compartido o falle `test_arquitectura` |
| [06-state-y-contratos.md](references/06-state-y-contratos.md) | leas/escribas `session.state` o `ResultadoFlujo` |
| [07-servicios-y-tools.md](references/07-servicios-y-tools.md) | integres una API externa o una tool |
| [08-configuracion-y-despliegue.md](references/08-configuracion-y-despliegue.md) | agregues variables, dependencias o toques CI/CD |
| [09-testing.md](references/09-testing.md) | escribas tests |
| [10-antipatrones-y-deuda-plantilla.md](references/10-antipatrones-y-deuda-plantilla.md) | vayas a copiar codigo de la plantilla como ejemplo |
| [11-checklist-revision.md](references/11-checklist-revision.md) | cierres un feature o revises un PR |
