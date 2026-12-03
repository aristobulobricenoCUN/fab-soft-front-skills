# fab-soft-front-skills

Repositorio de skills y guías de referencia para el equipo Front Angular de la Fábrica de Software.

## Propósito

Este repositorio centraliza las convenciones, reglas de código, guías de testing y arquitecturas de referencia para asegurar consistencia y calidad en los proyectos Angular del equipo.

## Stack Tecnológico

- **Framework**: Angular 17+ (standalone components)
- **UI**: Angular Material + Bootstrap 5
- **Testing**: Jest
- **Estado**: Signals
- **TypeScript**: Strict mode

---

## Skills Disponibles

### angular-architect-fab

Guía de arquitectura para crear proyectos Angular con la **Arquitectura FAB** (Fábrica Architecture Base).

**Patrones incluidos:**

- Estructura de carpetas: `core/` + `shared/` + `modules/`
- Signal-based state management
- Functional HTTP interceptors
- Lazy loading con `loadComponent`
- inject() sobre constructor
- Guards de autenticación
- Mocks con Faker-js

**Contenido:**

- `skills/angular-architect-fab/SKILL.md` - Guía completa para agentes

### angular-jest-testing

Guías y reglas para testing unitario con Jest en Angular 17+.

**Incluye:**

- Configuración de tests
- Patrones de mocks y data generators con `@faker-js/faker`
- HTTP testing (HttpClient, httpResource)
- Validación de templates y formularios
- Manejo de efectos y errores reactivos
- Patrón `provideHttpClient()` + `provideHttpClientTesting()`

### adk-flujos-cun

Patrón de desarrollo de la plantilla `adk-starter-template` (Google ADK, arquitectura por flujos) para agentes de la Fábrica.

**Reglas principales:**

- Sugerir siempre renombrar `agente_ejemplo` y el flujo `consulta_estudiante` por nombres del proyecto
- Un flujo = un tipo de solicitud = una carpeta con anatomía cerrada (`flow.py`, `keys.py`, `tools.py`, `steps/`, `prompts/`)
- Test de independencia antes de agregar código a un flujo existente; máximo 6 pasos por flujo
- Regla de dependencias entre capas (`core`, `schemas`, `services`, `tools`, `pipeline`, `flows`)
- Decide en Python (gates), redacta con el LLM; solo `pipeline/cierre.py` escribe en Zoho

**Contenido:**

- `skills/adk-flujos-cun/SKILL.md` - Reglas y flujos de trabajo
- `skills/adk-flujos-cun/references/` - 11 guías (estructura, renombrado, flujos, pasos, capas, state, servicios, configuración, testing, anti-patrones, checklist)
- `skills/adk-flujos-cun/scripts/auditar_proyecto.py` - Auditoría de solo lectura del proyecto

```bash
python skills/adk-flujos-cun/scripts/auditar_proyecto.py <raiz-del-proyecto-adk>
```

### adk-deploy-secrets-cun

Ajusta el `.github/workflows/deploy.yml` de un agente ADK para que las credenciales se lean de **GitHub Secrets** (`${{ secrets.X }}`) y no de Variables (`${{ vars.X }}`), que se ven en texto plano en los logs de Actions.

**Alcance cerrado:**

- Solo edita `deploy.yml`; no toca código, `.env`, ni la configuración de GitHub
- Trabaja solo con nombres de variables, nunca con valores
- El dev abre el PR a los ambientes implantados y envía el correo al líder; el líder crea los Secrets, aprueba y despliega

**Contenido:**

- `skills/adk-deploy-secrets-cun/SKILL.md` - Procedimiento y alcance
- `skills/adk-deploy-secrets-cun/references/` - Regla de clasificación, diff de ejemplo y comunicado al equipo con la plantilla del correo
- `skills/adk-deploy-secrets-cun/scripts/clasificar_envs.py` - Clasificador de solo lectura (sale con código 1 si quedan credenciales en `vars`)

```bash
python skills/adk-deploy-secrets-cun/scripts/clasificar_envs.py <raiz-del-proyecto-adk>
```

---

## Uso para Agentes

Consulta `AGENTS.md` para las convenciones que deben seguir los agentes de código en este workspace.

### Cargar una Skill

```bash
# En opencode, usar el comando /skill:
/skill angular-architect-fab
/skill angular-jest-testing
```

### Crear Nuevo Proyecto

1. Cargar skill `angular-architect-fab`
2. Proporcionar contexto del proyecto (APIs, módulos, integraciones)
3. El agente generará la estructura completa

---

## Comandos Comunes

```bash
npm run test          # Ejecutar tests
npm run lint         # Verificar código
npm run build        # Build de producción
npm run typecheck    # Verificación de tipos
```
