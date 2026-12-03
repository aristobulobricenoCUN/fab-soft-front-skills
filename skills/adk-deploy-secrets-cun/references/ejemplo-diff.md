# Ejemplo: cambio aplicado en `agent-apoyo-economico`

Cuatro zonas del `deploy.yml`. Fuera de ellas no se cambia nada.

## 1. Paso "Validar la configuracion de prod"

Las claves SECRET que este paso lee tambien pasan a `secrets`; si no, la
validacion recibe un valor vacio y aprueba sin revisar.

```diff
         env:
           EV_ZOHO_ESCALATION_PROPIETARIO_ID: ${{ vars.ZOHO_ESCALATION_PROPIETARIO_ID }}
-          EV_ZOHO_ORG_ID: ${{ vars.ZOHO_ORG_ID }}
+          EV_ZOHO_ORG_ID: ${{ secrets.ZOHO_ORG_ID }}
           EV_ZOHO_TOKEN_WEBHOOK_URL: ${{ vars.ZOHO_TOKEN_WEBHOOK_URL }}
-          EV_ZOHO_MCP_URL: ${{ vars.ZOHO_MCP_URL }}
+          EV_ZOHO_MCP_URL: ${{ secrets.ZOHO_MCP_URL }}
```

```diff
-            echo "Corrige las Variables en Settings → Environments → main y vuelve a lanzar."
+            echo "Corrige las Variables/Secrets en Settings → Environments → main y vuelve a lanzar."
```

## 2. Comentario de la lista `EV_*` (paso "Write env-vars file")

```diff
           # `EV_X: ${{ vars.X }}` (y cargarla en el Environment de GitHub).
+          # Credenciales e identificadores sensibles van como
+          # `EV_X: ${{ secrets.X }}` (Environment → Secrets, no Variables).
```

## 3. Lista `EV_*` (paso "Write env-vars file")

```diff
-          EV_GOOGLE_API_KEY: ${{ vars.GOOGLE_API_KEY }}
+          EV_GOOGLE_API_KEY: ${{ secrets.GOOGLE_API_KEY }}
           EV_AGENT_MODEL: ${{ vars.AGENT_MODEL }}
-          EV_ZOHO_MCP_URL: ${{ vars.ZOHO_MCP_URL }}
-          EV_ZOHO_ORG_ID: ${{ vars.ZOHO_ORG_ID }}
+          EV_ZOHO_MCP_URL: ${{ secrets.ZOHO_MCP_URL }}
+          EV_ZOHO_ORG_ID: ${{ secrets.ZOHO_ORG_ID }}
           EV_ZOHO_DESK_API_BASE_SANDBOX: ${{ vars.ZOHO_DESK_API_BASE_SANDBOX }}
           EV_ZOHO_TOKEN_WEBHOOK_URL: ${{ vars.ZOHO_TOKEN_WEBHOOK_URL }}
-          EV_ZOHO_TOKEN_WEBHOOK_USER: ${{ vars.ZOHO_TOKEN_WEBHOOK_USER }}
-          EV_ZOHO_TOKEN_WEBHOOK_PASS: ${{ vars.ZOHO_TOKEN_WEBHOOK_PASS }}
+          EV_ZOHO_TOKEN_WEBHOOK_USER: ${{ secrets.ZOHO_TOKEN_WEBHOOK_USER }}
+          EV_ZOHO_TOKEN_WEBHOOK_PASS: ${{ secrets.ZOHO_TOKEN_WEBHOOK_PASS }}
 ...
           EV_API_360_URL: ${{ vars.API_360_URL }}
-          EV_API_360_USERNAME: ${{ vars.API_360_USERNAME }}
-          EV_API_360_PASSWORD: ${{ vars.API_360_PASSWORD }}
+          EV_API_360_USERNAME: ${{ secrets.API_360_USERNAME }}
+          EV_API_360_PASSWORD: ${{ secrets.API_360_PASSWORD }}
 ...
           EV_API_AGREEMENTS: ${{ vars.API_AGREEMENTS }}
-          EV_API_AGREEMENTS_USERNAME: ${{ vars.API_AGREEMENTS_USERNAME }}
-          EV_API_AGREEMENTS_PASSWORD: ${{ vars.API_AGREEMENTS_PASSWORD }}
+          EV_API_AGREEMENTS_USERNAME: ${{ secrets.API_AGREEMENTS_USERNAME }}
+          EV_API_AGREEMENTS_PASSWORD: ${{ secrets.API_AGREEMENTS_PASSWORD }}
```

## 4. Mensaje de obligatorias faltantes (script Python del mismo paso)

```diff
             print("Cargala en Settings → Environments → "
-                  "main|develop → Variables.")
+                  "main|develop → Variables o Secrets (segun deploy.yml).")
```

El resto del script (lista `OBLIGATORIAS`, `FIJAS`, `clean()`) **no cambia**:
recorre todo `EV_*` sin importar si el valor vino de `vars` o de `secrets`.
