# 04 — Pasos: gates deterministas y LlmAgent

Un paso es **uno** de dos tipos. Elige con esta regla: *decide en Python, redacta con el LLM*.

| Necesitas... | Tipo de paso |
|---|---|
| validar datos, consultar una API, comparar montos/fechas/estados, decidir una rama | **Gate** (`PasoGate`) |
| clasificar texto libre, extraer datos de la descripcion, redactar el mensaje | **LlmAgent** |

Nunca pongas en un prompt una decision que Python puede tomar (umbrales, reglas de elegibilidad, calculos).

## 1. Gate determinista

```python
"""Paso 1 — Gate: el estudiante esta activo en el periodo actual."""

from __future__ import annotations

from typing import Any

from ....core import state as st
from ....core.gates import PasoGate, Veredicto
from ....tools.estudiantes import consultar_estudiante_activo
from .. import keys


class ValidarEstudiante(PasoGate):
    async def validar(self, state: Any) -> Veredicto:
        ticket = state.get(st.TICKET) or {}
        resultado = await consultar_estudiante_activo(ticket.get("numero_documento"))
        if resultado["status"] != "success":
            return Veredicto.detiene(
                "ESTUDIANTE_NO_ENCONTRADO",
                resultado.get("detalle", ""),
                comentario="No se encontro el estudiante en SINU; revisar manualmente.",
            )
        return Veredicto.pasa(state_ok={keys.ESTUDIANTE: resultado["data"]}, resumen="Estudiante activo.")


def build_validar_estudiante() -> ValidarEstudiante:
    return ValidarEstudiante(name="validar_estudiante", description="Valida que el estudiante este activo.")
```

Reglas:
- Hereda de `core.gates.PasoGate`; implementa solo `async def validar(self, state) -> Veredicto`.
- `PasoGate.__init__` ya pone `guard_flujo_detenido` y los callbacks de log: no los quites.
- Pasa → `Veredicto.pasa(state_ok={CLAVE: valor}, resumen=...)`. Usa constantes de `keys.py`/`core/state.py`.
- Detiene → `Veredicto.detiene("CODIGO_UPPER", detalle_tecnico, comentario=nota_para_humano)`.
- Nunca lances excepciones de negocio desde un gate: conviertelas en `detiene`.
- Datos personales en el state/log enmascarados con `core.pii`.
- HTTP siempre a traves de `services/` (directo o via una tool), nunca `httpx` en el paso.

## 2. Paso LlmAgent

```python
def build_redactar_respuesta(deps: AgentDependencies) -> LlmAgent:
    return LlmAgent(
        name="redactar_respuesta",
        model=deps.model,
        description="Redacta la respuesta al estudiante con los datos validados.",
        instruction=cargar_prompt(__file__, "redactar_respuesta"),
        include_contents="none",          # AgentTool no pasa historial: todo llega por state
        output_schema=ResultadoFlujo,     # o un schema intermedio del flujo
        output_key=st.RESULTADO_FLUJO,    # o una clave de keys.py
        before_agent_callback=[guard_flujo_detenido, log_before_agent],
        **LLM_CALLBACKS,
    )
```

Reglas:
- `model=deps.model` siempre. No crees otro `Gemini(...)` ni cambies el modelo.
- `instruction` siempre desde `prompts/<paso>.md` con `cargar_prompt(__file__, "<paso>")`. Nada de prompts largos en strings de Python.
- `include_contents="none"` en pasos de flujo.
- Salida estructurada con `output_schema` + `output_key`. Si el paso no es el ultimo, define un schema intermedio en `schemas/` y una clave en `keys.py`.
- `before_agent_callback` empieza con `guard_flujo_detenido`; anade `**LLM_CALLBACKS`.
- Si el LLM necesita tools: `tools=[...]` desde `flows/<flujo>/tools.py` o `tools/`. Las tools devuelven `{"status": ...}` y nunca lanzan.

## 3. Prompts

- Archivo `flows/<flujo>/prompts/<paso>.md`, mismo nombre que el paso.
- Inyecta state con `{clave?}` (el `?` evita error si falta).
- Estructura recomendada: rol → datos (`{ticket_context?}`, claves del flujo) → TAREA → SALIDA (campos del schema y valores permitidos) → REGLAS (no inventar datos, no incluir documento, idioma).
- Valores que deben ser fijos (p. ej. `plantilla`) se indican explicitamente en SALIDA.

## 4. Orden y corte del flujo

- El orden vive en `flow.py` (`sub_agents=[...]`); el docstring de `flow.py` lo describe.
- Gates primero, LLM al final (el LLM trabaja con datos ya validados).
- Si un paso detiene, los siguientes se omiten por `guard_flujo_detenido` y `cierre` envia `RESPUESTA_POR_DEFECTO` + nota interna.
- Desde una tool, detener con `tool_context.state.update(delta_detener("CODIGO", comentario=...))`.
- El **ultimo paso** deja `state[RESULTADO_FLUJO]` valido o el flujo queda detenido. No hay tercera opcion.

## 5. Tamano

- Un archivo de paso por agente; ~150 lineas maximo. Si crece, extrae acceso a datos a `services/` y logica reutilizable a `tools/`, o divide en dos pasos (respetando el limite de 6).
