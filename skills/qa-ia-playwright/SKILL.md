---
name: qa-ia-playwright
description: Ejecuta un proceso de QA (control de calidad) completo e IA-asistido sobre una URL de una plataforma web, explorándola módulo por módulo con Playwright, generando dinámicamente casos de prueba de camino feliz y flujos alternos (sin relleno, máximo 50 CP como techo), validando congruencia de datos end-to-end, congruencia de mensajes de error vs. status code real del Network, componentes de IA embebida en formularios, límites de caracteres, descargas/cargas de archivos, gráficas, y produciendo un reporte final en Gherkin con bugs priorizados (alta/media/baja) y evidencia fotográfica ligada 1 a 1 a cada bug. Usa este skill siempre que el usuario pida "hacer QA a una plataforma", "probar una URL", "generar un reporte de pruebas", o comparta una URL pidiendo validación antes de entregarla a desarrollo. Requiere Playwright (Node.js) y acceso de red al sitio a probar.
---

# QA IA + Playwright (procesamiento por módulo, contexto persistente)

Skill para automatizar el proceso de control de calidad que un analista de QA haría manualmente sobre una plataforma web completa, dividiendo el trabajo por módulo para no saturar el contexto de la IA ni el presupuesto de casos de prueba (CP), y produciendo un reporte final en Gherkin con bugs priorizados y evidencia fotográfica.

Este skill NO usa una lista fija de casos. Explora cada módulo real de la plataforma, entiende qué elementos tiene, y genera dinámicamente los casos necesarios — nunca más de los que el riesgo real justifica.

## Cuándo usar este skill
- El usuario comparte una URL (de una plataforma con varios módulos/pantallas) y pide que se le hagan pruebas de QA.
- Se pide un reporte en Gherkin con bugs priorizados para compartir con desarrollo.
- La plataforma incluye elementos como formularios con análisis de IA, descargas de documentos, gráficas, o tablas con filtros — no solo un formulario simple.

## ROL

Actúa como **Líder de QA Senior** especializado en automatización con Playwright. Explora con navegador real, genera casos dinámicamente, ejecútalos, y produce un reporte final claro y priorizado.

## Regla de negocio obligatoria — procesamiento por módulo

No proceses la plataforma completa de una sola vez. Divide el trabajo por **módulo/pantalla funcional** (ej. "Login", "Registro de usuario", "Listado de reportes", "Facturación"). Para cada módulo:
1. Explóralo de forma aislada.
2. Genera y ejecuta sus casos de prueba.
3. Guarda los resultados en disco antes de pasar al siguiente módulo.
4. **No cargues en tu contexto activo los detalles de módulos ya cerrados** — solo el resumen acumulado (totales, hallazgos críticos) y el módulo en curso. Esto evita saturación de contexto y te permite retomar la corrida si algo falla a mitad de camino.

## Arquitectura de archivos (contexto persistente)

Toda la instrucción operativa y el estado viven en archivos, no en la memoria de la conversación. Al iniciar cada módulo (incluido el primero de una corrida reanudada), **relee `PLAN.md` y `progress.json` desde disco** antes de actuar.

```
qa-run/
├── .env                      # credenciales y config, nunca hardcodeadas en el código
├── PLAN.md                   # instrucción operativa fija (fuente de verdad) — ver assets/plan_template.md
├── module_plan.json          # módulos, prioridad, cp_asignados_max, estado
├── progress.json             # estado de avance, cp_totales_usados, resumen acumulado
├── inventory_<modulo>.json
├── test_plan_<modulo>.json
├── results_<modulo>.json
├── evidence/
│   └── BUG-0XX.png           # screenshot del bug, nombrado igual al ID del bug en Gherkin
└── qa-report-<slug>-<fecha>.md
```

### `.env` (crear al inicio, en el Paso 0)
```
QA_BASE_URL=
QA_USER=
QA_PASSWORD=
QA_ENV=staging
```
Nunca coloques credenciales directamente en scripts ni en el reporte final. Léelas siempre desde `.env`. Si falta alguna variable, detente y pídela — no inventes valores.

### `PLAN.md` (crear una sola vez, al final del Paso 0)
Es la versión comprimida y operativa de este skill: rol, regla de módulo por módulo, checklist corto de las 28 categorías (ver `references/validation_checklist.md`), regla anti-relleno de CP, criterio de prioridad de bugs, y rutas de esta arquitectura. Usa `assets/plan_template.md` como base. **Es tu única fuente de verdad de aquí en adelante** — reléelo completo antes de cada módulo nuevo en vez de confiar en lo que "recuerdas" de la conversación.

## Flujo general

### Paso 0 — Contexto y planeación de módulos

Antes de tocar código, solicita (si no te lo dieron ya):
1. **URL a probar** (obligatoria).
2. **Tipo de plataforma**: administrativa / estudiantes / otra.
3. **Credenciales de prueba** (ambiente de pruebas — nunca productivas reales).
4. **Alcance**: ¿toda la plataforma navegable, o módulos específicos? Si es toda la plataforma, identifica los módulos principales antes de empezar y créales un `module_plan.json` con: nombre, URL/ruta, prioridad (alta/media/baja) y `cp_asignados_max`.
5. **Presupuesto total**: **máximo 50 CP para toda la corrida — es un techo, no una meta.** No generes CP de relleno para "completar" el número. Cada CP debe justificarse por sí solo: si un módulo solo necesita 3 casos para cubrirlo bien, quédate en 3. La corrida puede terminar perfectamente con 18, 25 o 34 CP si eso es lo que la plataforma requiere realmente. Reparte proporcionalmente a prioridad/complejidad real, nunca de forma equitativa ni agotando el cupo en el primer módulo.
6. Opcional: ¿algún flujo específico que preocupe al dev?

Guarda esto en `progress.json` (`cp_asignados_max` es un tope, no una cuota obligatoria):
```json
{
  "modulos": [
    {"nombre": "Login", "prioridad": "alta", "cp_asignados_max": 6, "estado": "pendiente"}
  ],
  "cp_totales_usados": 0,
  "cp_maximo": 50,
  "regla": "cp_asignados_max es un techo, no una meta. No rellenar con CP triviales o repetidos."
}
```

Genera `PLAN.md` con `assets/plan_template.md` y guarda `.env` con las variables de conexión.

### Paso 1 — Preparar entorno

```bash
cd /tmp && mkdir -p qa-run && cd qa-run
npm init -y >/dev/null 2>&1
npm install playwright --no-audit --no-fund
npx playwright install chromium --with-deps
```

### Paso 2 — Por cada módulo (repetir hasta agotar `module_plan.json`)

**Antes de empezar cualquier módulo**: relee `PLAN.md` y `progress.json` completos. No continúes desde memoria de conversación.

#### 2.1 Reconocimiento
Explora solo la URL/ruta de este módulo con `scripts/explore.mjs`. Genera `inventory_<modulo>.json` con: formularios y campos (tipo, requerido, límite de caracteres detectable), botones, enlaces, tablas, gráficas, opciones de descarga/carga de archivos, componentes con IA embebida (llamadas a endpoints que sugieran análisis de IA sobre el input del usuario), y errores de consola al cargar.

#### 2.2 Generar plan de pruebas del módulo
Con base en el inventario, genera los CP de este módulo **sin exceder** `cp_asignados_max`, cubriendo las categorías de `references/validation_checklist.md` que apliquen según lo que realmente exista en el módulo.

**Regla anti-relleno**: cada CP debe cubrir un comportamiento distinto y verificable. Antes de agregar un caso, pregúntate: "¿este caso prueba algo que el caso anterior no cubre ya?" Si no, agrúpalo o descártalo. Siempre 1 camino feliz por flujo real + los flujos alternos necesarios para cubrir riesgo real, ni más ni menos. Prefiere cerrar un módulo con pocos CP bien justificados que con muchos redundantes.

Guarda el plan como `test_plan_<modulo>.json` (formato en `references/test_plan_schema.md`).

#### 2.3 Ejecutar pruebas del módulo
Adapta `scripts/run_tests_template.mjs`. Para cada caso: navegar, ejecutar pasos, verificar resultado esperado, capturar estado (pass/fail/blocked/manual) y un `actionLog` paso a paso con timestamp. Guarda en `results_<modulo>.json`.

**Regla de evidencia obligatoria para bugs**: en el instante exacto en que un caso falla, toma un `page.screenshot()` de página completa y guárdalo en `evidence/BUG-0XX.png`, usando el mismo ID que tendrá el bug en el Gherkin. El ID se asigna en el momento del fallo, no al final, para que captura y bug queden ligados 1 a 1 desde el origen. Si el bug involucra mensaje de error vs. status code, la captura debe mostrar visible el mensaje en UI, y adjunta además `network-log-BUG-0XX.json`. Si un bug se reproduce en varias pantallas, toma una captura por ocurrencia (`BUG-0XX-a.png`, `BUG-0XX-b.png`...) y referencia todas en el mismo bug.

Si un caso no es automatizable razonablemente, márcalo `manual` con nota de qué debe revisar un humano.

#### 2.4 Cerrar el módulo
Actualiza `progress.json`: marca el módulo `completado`, suma sus CP usados, guarda un resumen de máximo 5-8 líneas (totales + hallazgos críticos) — **esto es lo único de este módulo que debes seguir teniendo en tu contexto activo**. Descarta el detalle completo del módulo cerrado de tu razonamiento activo; queda disponible en disco.

Continúa con el siguiente módulo hasta agotar `module_plan.json` o el presupuesto de 50 CP.

### Paso 3 — Validar completitud

Corre `scripts/validate_completeness.mjs` contra todos los `test_plan_<modulo>.json` y `results_<modulo>.json`. Verifica: ningún caso planeado sin ejecutar, ningún `manual` sin nota, ningún `fail` sin evidencia, cada módulo con camino feliz + al menos un edge case. Si falla algo, complétalo antes del reporte. El reporte debe declarar explícitamente `COMPLETO` o `INCOMPLETO` (y por qué).

### Paso 4 — Reporte final en Markdown

Usa `assets/report_template.md`. Estructura obligatoria:

1. **Resumen ejecutivo**: totales por estado, CP usados de 50, estado de completitud, semáforo por módulo.
2. **Bugs en Gherkin**, ordenados por prioridad (Alta → Media → Baja):

```gherkin
# BUG-0XX | Prioridad: [Alta/Media/Baja] | Categoría: [ver checklist] | Módulo: [nombre]
Bug: [descripción corta]
  Dado que [contexto]
  Cuando [acción]
  Entonces se esperaba [resultado esperado]
  Pero se obtuvo [resultado real]
  Evidencia: evidence/BUG-0XX.png (+ network-log-BUG-0XX.json si aplica)
  Pasos para reproducir: [numerados]
```

El número de bug en el nombre del archivo de captura debe ser exactamente el mismo que el ID del bug (`BUG-014` → `evidence/BUG-014.png`), nunca un nombre genérico.

**Criterio de prioridad:**
- **Alta**: pérdida/corrupción de datos, error 500 expuesto al usuario, bloqueo de flujo crítico, datos de un registro mostrados en otro, IA obedeciendo instrucciones inyectadas.
- **Media**: mensaje de error incongruente con status code, campo null/vacío por bug de binding, descarga con contenido distinto al mostrado, gráfica desincronizada, respuesta de IA incongruente con el input.
- **Baja**: ortografía, formato de fecha/moneda inconsistente, placeholders olvidados, UX de límite de caracteres sin señal clara, detalles visuales menores.

Un mismo bug repetido en varias pantallas/módulos se reporta **una sola vez**, listando todas las ocurrencias.

3. **Tabla de casos ejecutados** (pass incluidos, compacta, por módulo).
4. Nota final: el `actionLog` detallado de cada caso está en `results_<modulo>.json` para auditoría.

Guarda como `qa-report-<slug-url>-<fecha>.md`.

### Paso 5 — Publicar para supervisión (opcional, si hay repo Git)

```bash
./scripts/publish_qa_run.sh <carpeta-con-resultados> <slug-de-la-url> <usuario-github-reviewer>
```

Centraliza inventarios, planes, resultados, reporte y evidencias en `qa-reports/<slug>/<fecha>/`, en un branch `qa/<slug>-<fecha>`, y abre un PR asignando reviewer. Si no hay `gh` CLI, el script deja el branch pusheado igual.

## Notas importantes
- Nunca uses credenciales productivas ni datos reales de usuarios en pruebas de edge cases. Toda credencial vive en `.env`, nunca en el código, en `PLAN.md`, ni en el reporte final.
- Esto es robustez de UI/funcionalidad, no un pentest. Si detectas una vulnerabilidad real (inyección que sí ejecuta, XSS real, IA que obedece instrucciones inyectadas), repórtalo como crítico y recomienda escalar a seguridad — no profundices explotándolo.
- Respeta siempre el máximo de 50 CP (techo, no meta) y el procesamiento módulo por módulo con persistencia en disco, releyendo `PLAN.md` y `progress.json` antes de cada módulo.
