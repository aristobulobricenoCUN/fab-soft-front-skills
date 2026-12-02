# 10 — Anti-patrones y deuda conocida de la plantilla

## 1. Anti-patrones prohibidos

| Anti-patron | Correccion |
|---|---|
| Conservar `agente_ejemplo` / `consulta_estudiante` | Renombrar (02) |
| `.py` sueltos en la raiz de `flows/<flujo>/` | Paso, service, tool o flujo nuevo (03) |
| Varios tipos de solicitud dentro de un flujo con ramas | Un flujo por tipo (03) |
| Flujo con > 6 pasos sin ADR | Dividir o ADR (03) |
| Un flujo importa otro flujo | Subir lo compartido a `tools/`/`core/` (05) |
| Copiar y pegar un paso entre flujos | Logica en `tools/`/`services/`, paso delgado en cada flujo |
| Flujo registrado en disco pero no en `FLOW_BUILDERS` | Registrar o eliminar |
| `description` de flujo generica o solapada con otra | Descripcion excluyente (03) |
| Decision de negocio en el prompt | Gate determinista (04) |
| Prompt largo en string de Python | `prompts/<paso>.md` + `cargar_prompt` |
| Strings sueltos como claves de state | Constantes en `keys.py`/`core/state.py` (06) |
| Flujo que escribe en Zoho | Devolver `ResultadoFlujo`; el cierre escribe (06, 07) |
| `httpx`/`requests` fuera de `core/http.py` | `services/` + `request_json` (07) |
| Tool que lanza excepciones | Retornar `{"status": ...}` (07) |
| `os.getenv` al importar | `requerir_env` en la llamada / `core/settings.py` (08) |
| Cambiar `AGENT_MODEL` o crear otro `Gemini(...)` sin pedido | `deps.model` |
| Relajar `test_arquitectura.py` | Mover el codigo a la capa correcta |
| Tests que afirman texto del LLM | Evals con `agents-cli eval` |
| `print`, `breakpoint`, PII en logs, SQL | Logger `adk.pipeline`, `core.pii`, solo HTTP |
| Segundo agente en `agents/` del mismo repo | Otro repo o flujo nuevo |

## 2. Deuda de la plantilla: NO copiar como ejemplo

La plantilla trae codigo heredado que no cumple sus propias reglas. Si lo encuentras, **no lo tomes como patron** y, si la tarea lo toca, propon corregirlo:

| Codigo | Problema | Patron correcto |
|---|---|---|
| `tools/zoho_attachments.py` | usa `httpx` directo, lee `ZOHO_DESK_BASE_URL` al importar, lanza `ValueError` | service + `request_json` + tool que no lanza |
| `tools/zoho_actions.py` (~960 lineas) | mezcla cliente MCP, secuencia de negocio y HTML | separar cliente, acciones y builders de HTML |
| `_build_survey_template` | "privado" pero usado como API por `cierre.py` | funcion publica |
| `AgentDependencies.mcp_toolsets`, `reasignar_ticket_a_departamento`, `tools/zoho_tools.py` | codigo no cableado a ningun agente | cablearlo o no imitarlo |
| `ResultadoFlujo.cerrar_ticket=True` vs `RESPUESTA_POR_DEFECTO` con `False` | defaults opuestos | fijar `cerrar_ticket` explicito |
| `deploy.yml`: `FIRESTORE_DATABASE=categorizador-*` | resto del repo origen | ajustar al proyecto |
| Logger `__name__` en `zoho_*`, `http.py`, `ticket_payload.py` | inconsistente | `logging.getLogger("adk.pipeline")` |
| `print` no bloqueado por el CI (ni ruff `T20`) | la regla existe pero no se verifica | no usar `print` igualmente |
| `test_arquitectura` no cubre `pipeline` ni `flows → pipeline` | huecos | cumplir las reglas de 05 aunque el test no falle |
| `ZOHO_ESCALATION_DEPARTMENT_ID` descrito como "reasigna" pero el cierre no reasigna | doc vs comportamiento | leer `cierre.py` antes de asumir |
