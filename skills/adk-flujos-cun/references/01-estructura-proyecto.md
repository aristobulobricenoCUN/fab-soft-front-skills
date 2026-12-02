# 01 — Estructura del proyecto

Fuente: `adk-starter-template` (`AGENTS.md`, `docs/adr/0001-arquitectura-por-flujos.md`).

## Arbol de la raiz

```
.devcontainer/                 dev container (servicio adk-dev de docker-compose)
.github/workflows/deploy.yml   unico CI: security -> tests -> deploy a Cloud Run
agents/                        raiz de la app ADK (adk web . / adk api_server .); pythonpath de pytest
  <agente>/                    el paquete del agente (NUNCA "agente_ejemplo" en un proyecto real)
config/mcp/servers.yaml        servidores MCP con expansion ${VAR}
docs/adr/                      decisiones de arquitectura (NNNN-tema.md)
docs/diagramas/                diagramas del agente
examples/                      payloads para pegar en adk web (ticket_ejemplo.json)
scripts/check_env_vars.py      valida EV_X <-> X=${EV_X} en deploy.yml
tests/unit/                    espejo de agents/<agente>/
tests/integration/             pruebas contra servicios reales (opcional)
.env.example                   fuente de verdad de variables de entorno
Dockerfile, docker-compose.yml multi-stage base -> deps -> dev | runtime, usuario no root
requirements.txt               dependencias pineadas con ==
requirements-dev.txt           pytest, respx, ruff
pyproject.toml                 config de ruff y pytest (sin [project])
AGENTS.md, CLAUDE.md, README.md
```

## Arbol de `agents/<agente>/`

```
__init__.py              from . import agent   (ADK busca root_agent en <paquete>.agent)
agent.py                 root_agent = build_root_agent()   -- sin logica
orchestrator.py          PipelineGuard -> SequentialAgent[ingesta, router, cierre]; ROOT_AGENT_NAME
core/                    infraestructura transversal SIN negocio
  callbacks.py           log_before/after_agent, log_before/after_tool, LLM_CALLBACKS
  deps.py                AgentDependencies(model), build_dependencies()
  gates.py               PasoGate (BaseAgent sin LLM) + Veredicto.pasa/detiene
  guards.py              guard_flujo_detenido, delta_detener, evento_detener
  http.py                request_json, requerir_env, ServiceError...
  idempotency.py         lock Firestore por ticket_id
  pii.py                 mascara_cedula, enmascarar_texto, enmascarar_dict
  pipeline_guard.py      PipelineGuard(BaseAgent)
  prompts.py             cargar_prompt(__file__, nombre)
  settings.py            UNICO lector de variables de plataforma
  state.py               claves globales de session.state
  templates.py           render_template(nombre, valores)
  ticket_payload.py      desempaque de Pub/Sub, HTML -> texto
  integrations/mcp/      config y factory de toolsets MCP
flows/                   un paquete por tipo de solicitud (vertical slice)
  __init__.py            FLOW_BUILDERS + build_flows(deps)
  <flujo>/               ver 03-flujos-anatomia-e-independencia.md
pipeline/                etapas que recorre TODO ticket
  ingesta.py             parsea, reclama idempotencia, escribe TicketContext
  router.py              LlmAgent con tools=[AgentTool(flow) ...]
  cierre.py              UNICO que escribe en Zoho
  prompts/router.md
schemas/                 modelos Pydantic (APIs y contratos de state)
  flujo.py               ResultadoFlujo: contrato flujo -> cierre
  ticket.py              TicketContext
services/                un cliente HTTP por sistema externo
templates/               HTML de respuesta ({{ mensaje }}, {{ numero_ticket }}...)
tools/                   tools compartidas (zoho_actions, zoho_attachments, zoho_tools)
```

## Que va y que NO va en cada carpeta

| Carpeta / archivo | Que va aqui | Que NO va aqui |
|---|---|---|
| `agent.py` | `root_agent = build_root_agent()` | logica |
| `orchestrator.py` | arma `PipelineGuard → [ingesta, router, cierre]` | pasos de un flujo |
| `pipeline/` | etapas comunes a todo ticket + `prompts/router.md` | logica de un tipo de solicitud |
| `flows/<flujo>/flow.py` | orden de los pasos del flujo | implementacion de pasos |
| `flows/<flujo>/steps/` | un archivo por paso | clientes HTTP, helpers sueltos |
| `flows/<flujo>/prompts/` | instrucciones `.md` de los LlmAgent del flujo | codigo |
| `flows/<flujo>/keys.py` | claves de state propias del flujo | claves globales |
| `flows/<flujo>/tools.py` | tools usadas solo por este flujo | tools compartidas |
| `tools/` | tools compartidas entre flujos o con cierre | logica de un solo flujo |
| `services/` | un cliente HTTP por sistema externo | decisiones de negocio, `session.state` |
| `schemas/` | modelos Pydantic | logica |
| `core/` | infraestructura transversal | negocio |
| `templates/` | HTML de respuesta | logica |

## Cadena de descubrimiento y ejecucion

1. ADK carga `agents/<agente>/__init__.py` → `from . import agent`.
2. `agent.py` expone `root_agent = build_root_agent()`.
3. `orchestrator.build_root_agent()` crea `deps = build_dependencies()` (un solo `Gemini(model=AGENT_MODEL)` compartido), construye `build_flows(deps)` y los entrega a `build_router`.
4. El router (LLM) elige el flujo por su `description` y lo ejecuta como `AgentTool`.
5. El flujo deja `resultado_flujo` en el state; `cierre` lo lee, renderiza la plantilla y escribe en Zoho.

Un proyecto tiene **un agente por repositorio** (`agents/<agente>/`). Si aparecen dos carpetas de agente en `agents/`, es una senal de que se debio crear otro repositorio o un flujo nuevo; reportalo.
