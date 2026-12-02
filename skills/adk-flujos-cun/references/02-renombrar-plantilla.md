# 02 — Renombrar la plantilla

`agente_ejemplo` (agente) y `consulta_estudiante` (flujo) son nombres de la plantilla. Un proyecto real **siempre** debe renombrarlos. El agente que use esta skill lo sugiere de forma proactiva aunque la peticion sea otra.

## 1. Como proponer el nombre del agente

Fuentes, en orden:
1. Nombre del repositorio: `agent-saldos-a-favor` → `saldos_a_favor`; `agent-gestion-arl` → `gestion_arl`.
2. Proceso de negocio descrito en `README.md`, PRD o historia de usuario.
3. Departamento/area de Zoho que atiende el agente.

Reglas del nombre:
- `snake_case`, ASCII, sin tildes ni `ñ` (es nombre de paquete Python).
- Sin prefijo `agente_`/`agent_` (ya vive en `agents/`).
- Prohibidos: `ejemplo`, `example`, `test`, `demo`, `prueba`, `nuevo`, `mi_agente`, `v2`, `final`.
- Corto (≤ 30 caracteres) y estable: el nombre aparece en la URL `/apps/<agente>/trigger/pubsub` y en la coleccion Firestore.

Formato de la sugerencia al usuario:

```
El proyecto conserva el nombre por defecto de la plantilla (agents/agente_ejemplo).
Propongo renombrarlo a uno de estos:
  1. saldos_a_favor        (del repo agent-saldos-a-favor)
  2. devolucion_saldos     (del proceso descrito en el README)
¿Cual prefieres? Renombrarlo toca ~20 archivos (codigo, tests, pyproject, deploy.yml, docs).
```

## 2. Como proponer el nombre del flujo de ejemplo

`consulta_estudiante` es generico a proposito. Reemplazalo por el **tipo de solicitud** que atiende el flujo: `solicitud_devolucion`, `consulta_saldo`, `emision_recibo`. Si el agente atiende varios tipos, son varios flujos (ver 03).

## 3. Checklist de renombrado del agente

Sustituye `<nuevo>` por el nombre elegido y `<nuevo-kebab>` por su version con guiones.

| # | Archivo | Que cambiar |
|---|---|---|
| 1 | `agents/agente_ejemplo/` | renombrar carpeta a `agents/<nuevo>/` (`git mv`) |
| 2 | `agents/<nuevo>/orchestrator.py` | `ROOT_AGENT_NAME = "<nuevo>"` y la `description` del `PipelineGuard` |
| 3 | `pyproject.toml` | `[tool.ruff.lint.isort] known-first-party = ["<nuevo>"]` |
| 4 | `.github/workflows/deploy.yml` | `IMAGE_NAME: adk-<nuevo-kebab>`; revisar restos del repo origen (p. ej. `FIRESTORE_DATABASE=categorizador-${ENVIRONMENT}`) |
| 5 | `tests/**/*.py` | imports absolutos `from agente_ejemplo...` → `from <nuevo>...` (conftest, test_agent, core/*, pipeline/*, tools/*, flows/*) |
| 6 | `README.md` | titulo, rutas y comandos |
| 7 | `CLAUDE.md` | endpoint `POST /apps/<nuevo>/trigger/pubsub` |
| 8 | `examples/README.md` | nombre de la app en `adk web` |
| 9 | `CHANGELOG.md` | entrada "Renombrado desde la plantilla" |

Efectos colaterales a advertir:
- `core/idempotency.py` deriva la coleccion Firestore del nombre de la carpeta (`<agente>_idempotency`). Renombrar despues de desplegar crea una coleccion nueva y pierde los locks previos: hazlo antes del primer despliegue o coordina la migracion.
- La URL del trigger Pub/Sub cambia: actualizar la suscripcion push.

Comando de reemplazo sugerido (revisar el diff antes de commitear):

```bash
git mv agents/agente_ejemplo agents/<nuevo>
grep -rl "agente_ejemplo" --include="*.py" --include="*.toml" --include="*.md" . \
  | xargs sed -i "s/agente_ejemplo/<nuevo>/g"
sed -i "s/adk-agente-ejemplo/adk-<nuevo-kebab>/" .github/workflows/deploy.yml
```

## 4. Checklist de reemplazo del flujo `consulta_estudiante`

1. `git mv agents/<nuevo>/flows/consulta_estudiante agents/<nuevo>/flows/<flujo>`.
2. `flow.py`: `name="flujo_<flujo>"` y una `description` real (ver 03). Quitar el texto "Flujo por defecto de la plantilla".
3. `flows/__init__.py`: import y entrada en `FLOW_BUILDERS`.
4. Docstrings de `__init__.py` y `steps/*.py` que dicen "EJEMPLO ... Reemplazar o borrar".
5. `git mv tests/unit/flows/consulta_estudiante tests/unit/flows/<flujo>` y sus imports.
6. `tests/unit/test_agent.py` y `tests/unit/pipeline/test_router.py` tienen `flujo_consulta_estudiante` hardcodeado: actualizarlos.
7. Prompt `prompts/redactar_respuesta.md`: reescribir para el caso real.

## 5. Verificacion

```bash
grep -rniE "agente_ejemplo|agente-ejemplo|consulta_estudiante" . --exclude-dir=.git --exclude-dir=.venv
# => 0 resultados (salvo CHANGELOG)
pytest
python <ruta-skill>/scripts/auditar_proyecto.py .
```
