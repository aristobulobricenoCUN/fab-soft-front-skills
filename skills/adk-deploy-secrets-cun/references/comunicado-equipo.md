# Comunicado al equipo ADK: credenciales del deploy a GitHub Secrets

> Texto listo para pegar en el grupo o enviar por correo. Completa los campos `<...>`.

---

## Mensaje para el grupo

🔐 **PRIORITARIO — Ajuste de seguridad en los agentes ADK**

Equipo, necesitamos corregir una posible vulnerabilidad: nuestros `deploy.yml`
leen **todas** las variables desde **Variables** de GitHub (`vars.X`), incluidas
API keys, usuarios y contraseñas. Las Variables se ven en texto plano en los logs
de Actions. Las credenciales deben leerse desde **Secrets** (`secrets.X`).
Por favor priorícenlo.

Ustedes ajustan el código y suben los PR. **Yo configuro los Secrets en GitHub
y hago los despliegues.**

**Paso 1 — Bajar la skill y ajustar el `deploy.yml`**
1. Actualicen el repo de skills y usen la skill `adk-deploy-secrets-cun`
   (pídanle a su agente: *"Usa la skill adk-deploy-secrets-cun para mover las
   credenciales del deploy.yml a secrets"*).
2. La skill les muestra qué variables pasan a Secret y cambia solo esas en
   `.github/workflows/deploy.yml` (`vars.X` → `secrets.X`). Ningún otro archivo
   debe cambiar.

**Paso 2 — Ramas por ambiente (atentos al gitflow)**
Revisen si `develop` y `main` están desfasadas:
```bash
git fetch origin
git log --oneline origin/main..origin/develop   # cambios en develop que no están en main
git log --oneline origin/develop..origin/main   # cambios en main que no están en develop
```
- **Si están iguales** → una rama `fix/env-secrets` desde `develop`, PR a
  `develop`. Cuando dev esté probado, se promueve a `main` como siempre.
- **Si están desfasadas** → dos ramas separadas, cada una con el mismo ajuste:
  - `fix/env-secrets-develop` desde `develop` → PR a `develop`
  - `fix/env-secrets-main` desde `main` → PR a `main`
- Solo para los **ambientes implantados**: si el agente no está en producción,
  no abran nada hacia `main`.
- **No hagan merge** de los PR.

**Paso 3 — Enviarme el correo**
Asunto: `[ADK secrets] <nombre-del-repo>`
Incluyan los enlaces a los PR y **adjunten un `.txt`** con **solo las variables
que pasaron a Secret**, por ambiente (plantilla abajo). Si dudan, las que se
ajustaron son las que en el `deploy.yml` ahora dicen `secrets.`
⚠️ **Solo nombres, nunca valores.** No guarden el `.txt` dentro del repo ni lo
commiteen.

**Paso 4 — Despliegue (lo hago yo)**
1. Creo los Secrets en GitHub, apruebo el PR y despliego en **dev**.
2. Probamos juntos en dev.
3. Si todo está bien, despliego en **prod**.
4. Les confirmo por respuesta al correo.

❌ **No hagan:** crear o borrar Secrets/Variables en GitHub, modificar `.env`
ni otros archivos en este PR, hacer merge, ni compartir valores de credenciales
por ningún medio.

Fecha límite: `<fecha>`. Dudas: `<canal o persona>`.

---

## Plantilla del `.txt` adjunto

Nombre del archivo: `secrets-<nombre-del-repo>.txt`

```
Repositorio: <org>/<repo>
PR develop: <enlace>
PR main:    <enlace | no aplica (no implantado en prod)>

Variables que pasaron a Secret (solo nombres):

[develop]
GOOGLE_API_KEY
API_360_USERNAME
API_360_PASSWORD
...

[main]
GOOGLE_API_KEY
API_360_USERNAME
API_360_PASSWORD
...

Dudosas (marcadas como Secret): <ninguna | lista>
```

---

## Checklist del líder (uso interno, no se envía)

Por cada correo recibido:

1. [ ] Revisar cada PR: solo cambia `.github/workflows/deploy.yml`, sin valores,
       y coincide con el `.txt`.
2. [ ] En **Settings → Environments → `develop`**, crear cada Secret con el
       **mismo nombre**. Para copiar el valor actual de la Variable sin mostrarlo:
       ```bash
       gh variable get X --env develop -R <org>/<repo> \
         | gh secret set X --env develop -R <org>/<repo>
       ```
3. [ ] Aprobar y hacer merge del PR de `develop` → en el log del paso
       "Write env-vars file" no aparece "Variable obligatoria vacia".
4. [ ] Prueba funcional en dev con el dev responsable.
5. [ ] Repetir pasos 2–4 para `main` (Secrets del environment `main`, PR de
       `main` o promoción `develop` → `main`).
6. [ ] Borrar las Variables migradas en cada environment.
7. [ ] Responder el correo confirmando.
8. [ ] Cuando todos los agentes que comparten una credencial estén migrados,
       coordinar la **rotación** con el dueño del sistema y revocar la vieja.
