# 03 — Flujos: anatomia e independencia

Un flujo es la unidad de escalabilidad del agente. Agregar un tipo de solicitud debe ser **agregar una carpeta**, no engordar una existente (ADR 0001: vertical slices por flujo; se rechazo organizar por capa tecnica).

## 1. Anatomia cerrada

```
flows/<flujo>/
├── __init__.py        """Flujo <flujo>: <que tipo de solicitud atiende>."""
├── flow.py            build_flow(deps) -> SequentialAgent
├── keys.py            SOLICITANTE = "solicitante"
├── tools.py           (opcional) tools usadas SOLO por este flujo
├── steps/
│   ├── __init__.py
│   ├── <paso_1>.py    gate (PasoGate) + build_<paso_1>()
│   └── <paso_n>.py    LlmAgent + build_<paso_n>(deps)
└── prompts/
    └── <paso_n>.md    instruccion del paso LLM (mismo nombre que el paso)
```

En la raiz del flujo **no** se permite nada mas. Si sientes la necesidad de un `helpers.py`, `utils.py`, `common.py`, `validaciones.py` o `otro_caso.py` dentro del flujo:
- Es logica de un paso → va dentro del archivo del paso o es un paso nuevo.
- Es acceso a un sistema externo → `services/<sistema>.py`.
- Es una tool que usa el LLM de este flujo → `flows/<flujo>/tools.py`.
- Lo usan dos flujos → `tools/` (negocio) o `core/` (infraestructura sin negocio).
- Es otro tipo de solicitud → **flujo nuevo**.

## 2. `flow.py`

```python
def build_flow(deps: AgentDependencies) -> SequentialAgent:
    return SequentialAgent(
        name="flujo_solicitud_devolucion",
        # El router elige el flujo leyendo esta descripcion.
        description=(
            "Atiende tickets donde el estudiante pide la DEVOLUCION de un saldo a favor "
            "(dinero pagado de mas). No aplica a consultas de saldo ni a pagos no registrados."
        ),
        before_agent_callback=[guard_flujo_detenido, log_before_agent],
        after_agent_callback=[log_after_agent],
        sub_agents=[
            build_validar_estudiante(),
            build_consultar_saldo(),
            build_redactar_respuesta(deps),
        ],
    )
```

- El docstring del modulo lista los pasos en orden con una linea cada uno (gate/LLM y que decide).
- `flow.py` **solo ordena**; no implementa logica.
- Se usa `SequentialAgent` aunque ADK 2.9 lo marque deprecado: `Workflow` aun no funciona dentro de `AgentTool`. No migrar hasta que un ADR lo decida.

### La `description` es el contrato con el router

- Di que tipo de solicitud atiende, con palabras que usaria el estudiante.
- Di explicitamente que **no** atiende si hay flujos vecinos parecidos.
- Dos flujos con descripciones solapadas = el router elige mal. Revisalas en conjunto cada vez que agregas uno.

## 3. Registro

```python
# flows/__init__.py
from .solicitud_devolucion.flow import build_flow as build_solicitud_devolucion
from .consulta_saldo.flow import build_flow as build_consulta_saldo

FLOW_BUILDERS: list[Callable[[AgentDependencies], BaseAgent]] = [
    build_solicitud_devolucion,
    build_consulta_saldo,
]
```

Un flujo que existe en disco pero no esta en `FLOW_BUILDERS` nunca se ejecuta (la auditoria lo marca).

## 4. Test de independencia

Antes de agregar un paso o archivo a un flujo existente:

```
¿Otro tipo de solicitud (otra description para el router)? ──si──▶ FLUJO NUEVO
        │no
¿Otro ResultadoFlujo (otra plantilla / otra decision de cierre)? ──si──▶ FLUJO NUEVO
        │no
¿Comparte < 50 % de los pasos con el flujo actual? ──si──▶ FLUJO NUEVO
        │no
¿Rama con >= 2 pasos que solo corren en un caso? ──si──▶ FLUJO NUEVO
        │no
¿Usa servicios externos que el resto del flujo no usa? ──si──▶ FLUJO NUEVO
        │no
¿steps/ quedaria con > 6 pasos? ──si──▶ dividir o ADR
        │no
PASO NUEVO en este flujo
```

Una bifurcacion simple (un gate que detiene o deja pasar) **no** es motivo de flujo nuevo. Una rama con su propia secuencia de pasos **si**.

Los pasos repetidos entre flujos no se copian: si dos flujos necesitan `validar_estudiante`, la logica sube a `tools/` o `services/` y cada flujo tiene su paso delgado que la invoca (un flujo nunca importa otro flujo).

## 5. Caso real: `consulta_estudiante` lleno de `.py`

Antes (incorrecto): un dev agrego casos nuevos dentro del flujo de ejemplo.

```
flows/consulta_estudiante/
├── flow.py                     # SequentialAgent con 11 pasos y ramas por "tipo"
├── keys.py
├── consulta_notas.py           # ✗ .py suelto en la raiz
├── certificados.py             # ✗ otro tipo de solicitud
├── helpers.py                  # ✗ cajon de sastre
├── sinu_client.py              # ✗ cliente HTTP dentro del flujo
├── steps/ (11 archivos)        # ✗ > 6 pasos
└── prompts/
```

Problemas: el router ve una sola `description` y no puede distinguir casos; el flujo crece sin limite; los tests de un caso rompen los del otro; nadie sabe que pasos aplican a que solicitud.

Despues (correcto):

```
services/sinu.py                         # cliente HTTP (+ schemas/sinu.py)
tools/estudiantes.py                     # logica compartida: validar estudiante activo
flows/__init__.py                        # FLOW_BUILDERS = [consulta_notas, solicitud_certificado]
flows/consulta_notas/
├── __init__.py  flow.py  keys.py
├── steps/ validar_estudiante.py  consultar_notas.py  redactar_respuesta.py
└── prompts/ redactar_respuesta.md
flows/solicitud_certificado/
├── __init__.py  flow.py  keys.py
├── steps/ validar_estudiante.py  verificar_paz_y_salvo.py  redactar_respuesta.py
└── prompts/ redactar_respuesta.md
```

Procedimiento de division:
1. Lista los tipos de solicitud que el flujo atiende hoy (uno por cada rama / `.py` suelto).
2. Crea un flujo por tipo con la anatomia cerrada y una `description` excluyente.
3. Mueve clientes HTTP a `services/`, logica compartida a `tools/`, infraestructura a `core/`.
4. Reparte las claves de `keys.py`; las que usan varios flujos y el cierre pasan a `core/state.py`.
5. Registra cada flujo en `FLOW_BUILDERS` y crea `tests/unit/flows/<flujo>/` por cada uno.
6. Ejecuta `pytest` (incluye `test_arquitectura`) y la auditoria.

## 6. Limite de pasos

- Maximo **6** archivos de paso en `steps/` (sin contar `__init__.py`).
- Excederlo exige: aplicar el test de independencia y dividir, **o** un ADR `docs/adr/NNNN-<flujo>-pasos.md` que nombre el flujo y explique por que no se divide.
- Un paso = un archivo = un `build_<paso>` = un `name`. No definas dos agentes en un mismo archivo de paso.
