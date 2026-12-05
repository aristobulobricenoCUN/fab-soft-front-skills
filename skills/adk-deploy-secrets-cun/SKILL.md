---
name: adk-deploy-secrets-cun
description: Ajuste del .github/workflows/deploy.yml de un agente ADK de la Fabrica de Software CUN para que las credenciales se lean de GitHub Secrets (secrets.X) en lugar de Variables (vars.X). Usala cuando un dev pida mover variables a secrets, ajustar el deploy.yml por credenciales en vars, o preparar el PR de migracion de envs. Solo edita deploy.yml y redacta el correo al lider con los NOMBRES de las variables movidas; no crea ni borra Secrets o Variables en GitHub, no despliega y nunca muestra valores.
license: MIT
---

# Skill: credenciales del deploy.yml de `vars` a `secrets`

## Proposito

Los agentes ADK heredaron un `deploy.yml` que lee todas las variables con
`${{ vars.X }}`, incluidas API keys y contrasenas. Las Variables de GitHub se ven
en texto plano en los logs de Actions y en la configuracion del repo. Esta skill
cambia **solo** las credenciales a `${{ secrets.X }}` y prepara lo que el dev
le envia al lider ADK.

Reparto de responsabilidades (no lo cambies):

| Dev + esta skill | Lider ADK |
|---|---|
| Edita `deploy.yml` | Crea los Secrets en los Environments de GitHub |
| Abre el PR a los ambientes implantados | Aprueba, despliega y verifica |
| Envia el correo con los nombres de las variables | Borra las Variables migradas y rota credenciales |

## Alcance cerrado (obligatorio)

- **Solo** modificas `.github/workflows/deploy.yml`.
- **No** tocas codigo Python, `.env`, `.env.example`, `Dockerfile`, otros
  workflows ni configuracion de GitHub.
- **No** ejecutas `gh secret set`, `gh variable set/delete`, `gcloud` ni nada que
  escriba fuera del repo. No haces merge ni despliegas.
- **Nunca** lees en voz alta, copias ni pegas **valores** de `.env`, Variables o
  Secrets. Trabajas solo con **nombres**. Si el dev pega un valor en el chat,
  pidele que no lo haga y no lo repitas.
- No cambias nombres de variables, ni el orden de la lista `EV_*`, ni la logica
  del script del paso "Write env-vars file".

## Procedimiento

### 1. Ambientes implantados
Lee el job de deploy (`environment:` y la logica de ramas; en la plantilla
`main` → prod y `develop` → dev). Pregunta al dev **cuales estan desplegados hoy**
(solo dev, o dev y prod). Solo esos van en el PR y en el correo.

### 2. Clasificar
Ejecuta el script de solo lectura:

```bash
python <ruta-skill>/scripts/clasificar_envs.py <raiz-del-proyecto>
```

Muestra la tabla al dev. Las filas marcadas `<- MIGRAR` son las que se leen de
`vars` y deben ir en `secrets`. La regla esta en
`references/regla-clasificacion.md`. Pregunta por cualquier clave dudosa que
no tenga sufijo de credencial pero pueda serlo (URL con token, webhook con
clave en la ruta); **si hay duda → SECRET**. Guarda la lista final: es la que va
en el correo.

### 3. Editar `deploy.yml`
Para cada clave SECRET, reemplaza `${{ vars.X }}` por `${{ secrets.X }}` **en
todas las lineas donde aparece**, no solo en "Write env-vars file". Los pasos de
validacion (ej. "Validar la configuracion de prod") tambien la leen: si los
dejas en `vars`, recibiran un valor vacio y la validacion dejara de validar sin
fallar.

Ademas:
- Cambia los mensajes que mandan a cargar en "Variables" por
  "Variables/Secrets" (paso de validacion y `print` del script de env-vars).
- En el comentario de la lista `EV_*`, agrega la convencion
  `EV_X: ${{ secrets.X }}` para credenciales.

Modelo del cambio: `references/ejemplo-diff.md`.

### 4. Verificar
1. Vuelve a correr `clasificar_envs.py`: debe terminar con
   `OK: ninguna clave SECRET se lee desde vars.` y codigo de salida 0.
2. YAML valido:
   `python -c "import yaml,sys; yaml.safe_load(open(sys.argv[1], encoding='utf-8'))" .github/workflows/deploy.yml`
3. Ningun paso hace `echo`/`print` del valor de una clave SECRET.
4. `git diff --stat` muestra **solo** `.github/workflows/deploy.yml`.

### 5. Ramas y PR por ambiente (gitflow)
Antes de crear la rama, revisa si `develop` y `main` estan desfasadas:

```bash
git fetch origin
git log --oneline origin/main..origin/develop
git log --oneline origin/develop..origin/main
```

- **Sin desfase** (ambos comandos vacios, o el dev confirma que lo de
  `develop` puede ir a prod): una rama `fix/env-secrets` desde `develop` → PR a
  `develop`. La promocion a `main` sigue el gitflow normal despues de probar dev.
- **Con desfase**: dos ramas, cada una con el mismo ajuste del paso 3 aplicado
  sobre su propia base (el `deploy.yml` puede diferir entre ramas: vuelve a
  correr el clasificador en cada una):
  - `fix/env-secrets-develop` desde `origin/develop` → PR a `develop`
  - `fix/env-secrets-main` desde `origin/main` → PR a `main`
- Solo ramas de ambientes **implantados**: si prod no esta implantado, nada
  hacia `main`.
- Titulo: `fix(ci): leer credenciales del deploy desde GitHub Secrets`.
- Descripcion: claves movidas (solo nombres) y la nota
  "Requiere que el lider cree los Secrets antes del merge".
- **No** hagas merge: el deploy fallaria con "Variable obligatoria vacia" hasta
  que el lider cree los Secrets.

### 6. Archivo `.txt` para el correo al lider
Genera `secrets-<nombre-del-repo>.txt` **fuera del repositorio** (ej. en el
escritorio del dev o una carpeta temporal; nunca dentro del repo ni en un
commit) con la plantilla de `references/comunicado-equipo.md` (seccion
"Plantilla del .txt adjunto"):
- enlaces a los PR por ambiente;
- **solo** las variables que pasaron a Secret, separadas por `[develop]` y
  `[main]` (las que en el `deploy.yml` de cada rama ahora dicen `secrets.` y
  antes decian `vars.`; no incluyas las que ya eran secrets, como `GCP_SA_KEY`);
- **sin valores**.

Recuerda al dev que envie el correo con asunto `[ADK secrets] <repo>`, los
enlaces a los PR y el `.txt` adjunto. Tu no envias correos.

## Referencias

- `references/regla-clasificacion.md` — que es SECRET y que es VAR.
- `references/ejemplo-diff.md` — cambio aplicado en `agent-apoyo-economico`.
- `references/comunicado-equipo.md` — comunicado del lider, paso a paso del dev
  y plantilla del correo.
- `scripts/clasificar_envs.py` — clasificador de solo lectura.
