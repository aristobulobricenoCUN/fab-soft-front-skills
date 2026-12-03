# Comunicado al equipo ADK: credenciales del deploy a GitHub Secrets

> Texto listo para enviar por correo o canal. Completa los campos `<...>`.

---

**Asunto:** Ajuste obligatorio en los agentes ADK: credenciales del `deploy.yml` de Variables a Secrets

Hola equipo,

Nuestros agentes ADK heredaron de la plantilla un `deploy.yml` que lee **todas**
las variables de entorno desde **Variables** de GitHub (`${{ vars.X }}`),
incluidas API keys, usuarios y contrasenas de servicio. Las Variables **no se
ocultan** en los logs de GitHub Actions y las ve cualquiera con acceso a la
configuracion del repo. Las credenciales deben leerse desde **Secrets**
(`${{ secrets.X }}`).

Cada responsable ajusta su agente y envia el PR. **La configuracion de los
Secrets en GitHub, la aprobacion del PR y el despliegue los hago yo.**

### Que debes hacer

1. Actualiza tu rama base (normalmente `develop`) y crea la rama
   `fix/env-secrets`.
2. Con tu agente de codigo (Claude Code, OpenCode, etc.), pide:
   > Usa la skill `adk-deploy-secrets-cun` para mover las credenciales del
   > deploy.yml a secrets.

   La skill esta en el repo de skills de la Fabrica:
   `skills/adk-deploy-secrets-cun/`.
3. La skill te muestra una tabla con las variables que deben pasar a Secret.
   Revisala; si alguna te genera duda, se marca como Secret y lo comentas en el
   correo.
4. Confirma que el **unico archivo modificado** es
   `.github/workflows/deploy.yml` y que el clasificador termina en
   `OK: ninguna clave SECRET se lee desde vars.`
5. Abre el PR **solo hacia los ambientes que tu agente tiene implantados**:
   - Solo dev implantado → PR a `develop`.
   - Dev y prod implantados → PR a `develop`; cuando yo lo apruebe y
     despliegue, PR de `develop` a `main`.
   - Titulo: `fix(ci): leer credenciales del deploy desde GitHub Secrets`.
6. **No hagas merge.** Si se hace merge antes de que yo cree los Secrets, el
   deploy falla con "Variable obligatoria vacia".
7. Enviame el correo con la plantilla de abajo.

### Que NO debes hacer

- No crees, edites ni borres Secrets o Variables en GitHub.
- No modifiques `.env`, `.env.example`, codigo Python ni otros workflows en este PR.
- **Nunca** pongas valores de credenciales en el correo, el PR, commits ni chats.
  Solo **nombres** de variables.

### Que hago yo al recibir tu correo

1. Creo los Secrets en cada Environment indicado.
2. Apruebo el PR, despliego y verifico el servicio.
3. Borro las Variables que ya quedaron en Secrets.
4. Te confirmo por respuesta al correo.

Fecha limite: `<fecha>`. Dudas: `<canal o persona>`.

Gracias.

---

## Plantilla del correo (dev → lider)

```
Asunto: [ADK secrets] <nombre-del-repo> — PR listo para revision

Repositorio: <org>/<repo>
PR: <enlace al PR>
Ambientes implantados: develop (dev) [ ]   main (prod) [ ]

Variables movidas a Secret (solo nombres, sin valores):

| Variable                  | develop | main |
|---------------------------|---------|------|
| GOOGLE_API_KEY            |    X    |  X   |
| API_360_USERNAME          |    X    |  X   |
| API_360_PASSWORD          |    X    |  X   |
| ...                       |         |      |

Variables dudosas (las marque como Secret): <ninguna | lista>
Observaciones: <opcional>
```

---

## Checklist del lider (uso interno, no se envia)

Por cada correo recibido:

1. [ ] Revisar el PR: solo cambia `.github/workflows/deploy.yml`, sin valores.
2. [ ] En **Settings → Environments → `develop`** (y `main` si aplica), crear
       cada Secret con el **mismo nombre**. Para copiar el valor actual de la
       Variable sin mostrarlo:
       ```bash
       gh variable get X --env develop -R <org>/<repo> \
         | gh secret set X --env develop -R <org>/<repo>
       ```
3. [ ] Aprobar y hacer merge → en el log del paso "Write env-vars file" no
       aparece "Variable obligatoria vacia" y se listan todas las claves.
4. [ ] Prueba funcional del agente en el ambiente.
5. [ ] Borrar las Variables migradas (`gh variable delete X --env ... -R ...`).
6. [ ] Responder el correo confirmando.
7. [ ] Repetir para `main` cuando llegue el PR `develop` → `main`.
8. [ ] Cuando todos los agentes que comparten una credencial esten migrados,
       coordinar con el dueno del sistema la **rotacion** y luego revocar la
       credencial vieja.
