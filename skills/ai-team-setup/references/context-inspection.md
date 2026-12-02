# Cómo completar `.ai-team/context/`

Objetivo: que `project-context.md`, `architecture-context.md` y `technical-conventions.md` describan el proyecto **tal como es**, con datos verificables. Trabaja en **solo lectura** sobre el repositorio: no ejecutes instalaciones, builds ni scripts del proyecto.

## Regla de oro

Solo escribe lo que hayas leído en un archivo del repositorio. Si algo es una inferencia razonable pero no está escrito, añade `(inferido de <archivo>)`. Si no hay evidencia, deja `PENDIENTE DE DEFINIR`. No inventes responsables, entornos, URLs ni procesos de despliegue. Nunca copies secretos: de `.env.example` u otros archivos de configuración anota solo **nombres** de variables, nunca valores; no abras `.env` reales.

Al final de cada archivo, en «Fuentes consultadas», lista las rutas leídas.

## Qué mirar (empieza por la lista `FUENTES DE CONTEXTO EN LA RAÍZ` del script)

| Dato | Dónde buscarlo |
|---|---|
| Nombre, descripción | `package.json` (`name`, `description`), `pyproject.toml` (`[project]`), `README.md` |
| Lenguaje y framework | dependencias de `package.json`/`pyproject.toml`/`requirements.txt`/`go.mod`/`pom.xml`; `angular.json`, `nest-cli.json` |
| Versión de runtime | `engines` en `package.json`, `.nvmrc`, `.node-version`, `requires-python`, `.python-version` |
| Gestor de paquetes | lockfile presente: `package-lock.json`, `pnpm-lock.yaml`, `yarn.lock`, `uv.lock`, `poetry.lock` |
| Comandos | `scripts` de `package.json`, `Makefile`, `[tool.*]`/`[project.scripts]` de `pyproject.toml`, README |
| Despliegue y entornos | `Dockerfile`, `compose.yaml`, `.github/workflows/`, `.gitlab-ci.yml`, `cloudbuild.yaml` |
| Estructura y módulos | árbol de `src/`, `app/`, `apps/`, `packages/` (2-3 niveles con Glob), `docs/` |
| Formateo y lint | `.editorconfig`, `.prettierrc*`, `eslint.config.*`, `.eslintrc*`, `ruff.toml`, `[tool.ruff]`, `.pre-commit-config.yaml` |
| Tipado | `tsconfig.json` (`strict`), `mypy.ini`, `[tool.mypy]` |
| Pruebas | `jest.config.*`, `vitest.config.*`, `karma.conf.js`, `pytest.ini`, `[tool.pytest.ini_options]`, umbrales de cobertura |
| Convenciones de commits/ramas | `commitlint.config.*`, `.husky/`, `CONTRIBUTING.md` |
| Reglas para agentes | `CLAUDE.md`, `AGENTS.md`, `.cursorrules`, `.github/copilot-instructions.md` — **referéncialos** en `technical-conventions.md`, no los copies |

## Estilo

- Español, frases cortas, viñetas. Sin relleno.
- Conserva los encabezados de la plantilla; sustituye solo los `PENDIENTE DE DEFINIR` que puedas sustentar.
- En `architecture-context.md`, describe la arquitectura de la **aplicación**; la del equipo de agentes vive en `../ARCHITECTURE.md`.
