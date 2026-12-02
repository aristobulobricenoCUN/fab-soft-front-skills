# 08 — Configuracion, dependencias y despliegue

## 1. Variables de entorno

- `.env.example` es la fuente de verdad. `.env` nunca se commitea (el CI lo verifica).
- Variables de **plataforma** (modelo, flags) se leen solo en `core/settings.py` (`agent_model()`, `flag_opt_in`, `flag_opt_out`, `zoho_write_enabled()`).
- Credenciales de **servicios** se leen en el service con `core.http.requerir_env`, en tiempo de llamada.
- Nunca leas `os.getenv` al importar un modulo de negocio.

### Variable nueva = 3 sitios

1. `.env.example` con comentario de para que sirve.
2. `.github/workflows/deploy.yml`, dos veces:
   - en `env:` → `EV_MI_VAR: ${{ vars.MI_VAR }}` (o `secrets.` si es secreta)
   - en `--set-env-vars` → `MI_VAR=${EV_MI_VAR}`
3. Variables/Secrets del environment de GitHub (`develop` y `main`).

Valida con:

```bash
python scripts/check_env_vars.py .github/workflows/deploy.yml
```

No renombres variables existentes aunque tengan typos (`WATERMARK_PRYMARY_MAME`): codigo y despliegue dependen de esos nombres.

## 2. Dependencias

- `requirements.txt` pineado con `==` (el CI lo exige). Dev en `requirements-dev.txt`.
- No agregar dependencias sin justificacion y aprobacion. Preferir lo que ya hay (`httpx` via `core/http`, `pydantic`, `pyyaml`).
- Excepciones de `pip-audit` solo en `security-audit-exceptions.txt` con motivo.
- No subir la version de `google-adk` sin revisar el ADR de `SequentialAgent`/`Workflow`.

## 3. Prohibido en codigo (CI security)

- SQL o drivers de base de datos.
- `print`, `breakpoint()`, `pdb`, `debug=True`. Usa `logging.getLogger("adk.pipeline")`.
- Credenciales, tokens o URLs con usuario/clave inline.
- PII en logs: enmascara con `core.pii` (los callbacks ya enmascaran eventos).

## 4. Despliegue

- No hay despliegue local: push a `develop` (dev) o `main` (prod) dispara `deploy.yml` (security → tests → deploy a Cloud Run).
- Imagen `adk-<agente-kebab>-{dev|prod}` en Artifact Registry. `IMAGE_NAME` debe reflejar el nombre real del agente (ver 02).
- Endpoint en Cloud Run: `POST /apps/<agente>/trigger/pubsub`.
- Prod valida que no haya org sandbox ni URLs de desarrollo.
- El procedimiento con `agents-cli` (deploy, publish, observabilidad) lo dicta `google-agents-cli-deploy`; no despliegues sin aprobacion humana.

## 5. Ejecucion local

```bash
pip install -r requirements.txt -r requirements-dev.txt
cd agents && adk web .                 # pega examples/ticket_ejemplo.json
docker compose up --build adk-dev
```

Agrega a `examples/` un ticket de ejemplo por cada flujo nuevo (`ticket_<flujo>.json`).
