# Regla de clasificacion: SECRET o VAR

Una variable del `deploy.yml` es **SECRET** si cumple **cualquiera** de estas:

| Criterio | Patron / ejemplos |
|---|---|
| Da acceso a algo | `*_KEY`, `*_API_KEY`, `*_TOKEN`, `*_SECRET`, `*_PASS`, `*_PASSWORD`, `*_PRIVATE_KEY`, `*_SA_KEY`, `*_CREDENTIALS` |
| Es el usuario de un par usuario/contrasena | `*_USER`, `*_USERNAME` |
| URL con credencial embebida | `ZOHO_MCP_URL` (la ruta lleva la clave del portal MCP); webhooks con token en la URL |
| Identificador de tenant protegido | `ZOHO_ORG_ID` |

Todo lo demas es **VAR**: modelo (`AGENT_MODEL`), URLs base de APIs
(`API_360_URL`, `ZOHO_DESK_API_BASE_*`), IDs de propietario
(`ZOHO_ESCALATION_PROPIETARIO_ID`), textos de plantillas (`WATERMARK_*`), enlaces
publicos (`SURVEY_URL`, `URL_SUCCESS`), flags y limites, audiencias OIDC.

**Si hay duda → SECRET.** Una VAR de mas en Secrets no rompe nada; una
credencial en Variables queda expuesta en los logs.

Lo que ya esta en `secrets` (ej. `GCP_SA_KEY`, `GCP_PROJECT_ID`) se deja como
esta: nunca se baja a `vars`.

## Ejemplo aplicado: `agent-apoyo-economico`

Claves movidas de `vars` a `secrets` (9):

| Clave | Motivo |
|---|---|
| `GOOGLE_API_KEY` | API key de Gemini |
| `ZOHO_MCP_URL` | URL con la clave del portal MCP |
| `ZOHO_ORG_ID` | Tenant protegido |
| `ZOHO_TOKEN_WEBHOOK_USER` | Usuario del webhook de token |
| `ZOHO_TOKEN_WEBHOOK_PASS` | Contrasena del webhook de token |
| `API_360_USERNAME` | Usuario de servicio App360 |
| `API_360_PASSWORD` | Contrasena App360 |
| `API_AGREEMENTS_USERNAME` | Usuario de servicio AppAlliances |
| `API_AGREEMENTS_PASSWORD` | Contrasena AppAlliances |

`ZOHO_MCP_URL` y `ZOHO_ORG_ID` tambien se leian en el paso
"Validar la configuracion de prod": se cambiaron ahi tambien.
