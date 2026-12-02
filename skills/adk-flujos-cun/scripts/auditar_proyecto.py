"""Auditoria de solo lectura de un agente ADK derivado de adk-starter-template.

Uso:
    python auditar_proyecto.py <raiz-del-proyecto>

Verifica las reglas de la skill adk-flujos-cun:
- nombre por defecto de la plantilla (agente_ejemplo, consulta_estudiante)
- anatomia cerrada de cada flows/<flujo>/
- maximo de pasos por flujo (o ADR que lo justifique)
- flow.py presente y flujo registrado en flows/__init__.py
- un flujo no importa otro flujo ni pipeline
- prompts de pasos LLM y tests espejo

Solo usa la biblioteca estandar y no modifica nada.
Codigo de salida: 1 si hay ERROR, 0 en otro caso.
"""

from __future__ import annotations

import ast
import re
import sys
from dataclasses import dataclass
from pathlib import Path

NOMBRE_PLANTILLA = "agente_ejemplo"
FLUJO_PLANTILLA = "consulta_estudiante"
MAX_PASOS = 6
PERMITIDOS_RAIZ_FLUJO = {"__init__.py", "flow.py", "keys.py", "tools.py", "steps", "prompts"}
IGNORAR = {"__pycache__", ".pytest_cache", ".ruff_cache"}
PALABRAS_PROHIBIDAS = {"agent", "agente", "adk", "ejemplo", "example", "test", "demo", "prueba"}


@dataclass
class Hallazgo:
    nivel: str  # ERROR | WARN | INFO
    regla: str
    mensaje: str


def sugerir_nombres(raiz: Path) -> list[str]:
    """Sugiere nombres de agente a partir del nombre del repositorio."""
    base = re.sub(r"[^a-z0-9]+", "_", raiz.resolve().name.lower()).strip("_")
    partes = [p for p in base.split("_") if p and p not in PALABRAS_PROHIBIDAS]
    sugerencias: list[str] = []
    if partes:
        sugerencias.append("_".join(partes))
        if len(partes) > 2:
            sugerencias.append("_".join(partes[:2]))
            sugerencias.append("_".join(partes[-2:]))
    return list(dict.fromkeys(s for s in sugerencias if s)) or ["<nombre_del_proceso>"]


def leer(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return ""


def auditar_nombre(raiz: Path, agentes: list[Path]) -> list[Hallazgo]:
    hallazgos: list[Hallazgo] = []
    senales: list[str] = []
    if any(a.name == NOMBRE_PLANTILLA for a in agentes):
        senales.append(f"carpeta agents/{NOMBRE_PLANTILLA}/")
    for agente in agentes:
        if f'ROOT_AGENT_NAME = "{NOMBRE_PLANTILLA}"' in leer(agente / "orchestrator.py"):
            senales.append(f"ROOT_AGENT_NAME en agents/{agente.name}/orchestrator.py")
    if "agente-ejemplo" in leer(raiz / ".github" / "workflows" / "deploy.yml"):
        senales.append("IMAGE_NAME con 'agente-ejemplo' en .github/workflows/deploy.yml")
    if f'"{NOMBRE_PLANTILLA}"' in leer(raiz / "pyproject.toml"):
        senales.append("known-first-party en pyproject.toml")
    if senales:
        sugerencias = ", ".join(sugerir_nombres(raiz))
        hallazgos.append(
            Hallazgo(
                "ERROR",
                "R1-renombrar",
                f"El proyecto conserva el nombre por defecto '{NOMBRE_PLANTILLA}' "
                f"({'; '.join(senales)}). Sugerencias: {sugerencias}. "
                "Ver references/02-renombrar-plantilla.md",
            )
        )
    return hallazgos


def imports_relativos_a_flows(modulo: Path, agente: Path) -> list[tuple[str, ...]]:
    """Destinos (relativos al agente) de cada ImportFrom del modulo."""
    try:
        arbol = ast.parse(leer(modulo))
    except SyntaxError:
        return []
    destinos: list[tuple[str, ...]] = []
    for nodo in ast.walk(arbol):
        if not isinstance(nodo, ast.ImportFrom):
            continue
        if nodo.level == 0:
            partes = (nodo.module or "").split(".")
            if partes and partes[0] == agente.name:
                destinos.append(tuple(partes[1:]))
            continue
        base = modulo.parent
        for _ in range(nodo.level - 1):
            base = base.parent
        try:
            rel = base.relative_to(agente).parts
        except ValueError:
            continue
        destinos.append((*rel, *((nodo.module or "").split(".") if nodo.module else ())))
    return destinos


def es_paso_llm(paso: Path) -> bool:
    return "LlmAgent(" in leer(paso)


def auditar_flujos(raiz: Path, agente: Path) -> list[Hallazgo]:
    hallazgos: list[Hallazgo] = []
    flows_dir = agente / "flows"
    if not flows_dir.is_dir():
        return [Hallazgo("ERROR", "R2-anatomia", f"agents/{agente.name} no tiene carpeta flows/")]

    flujos = sorted(
        p for p in flows_dir.iterdir() if p.is_dir() and not p.name.startswith("_") and p.name not in IGNORAR
    )
    if not flujos:
        hallazgos.append(Hallazgo("ERROR", "R2-anatomia", "flows/ no contiene ningun flujo"))

    registro = leer(flows_dir / "__init__.py")
    adrs = " ".join(leer(p) for p in (raiz / "docs" / "adr").glob("*.md")) if (raiz / "docs" / "adr").is_dir() else ""
    descripciones: dict[str, str] = {}

    for flujo in flujos:
        rel = f"flows/{flujo.name}"

        if flujo.name == FLUJO_PLANTILLA:
            hallazgos.append(
                Hallazgo(
                    "WARN",
                    "R1-renombrar",
                    f"{rel}: sigue el flujo de ejemplo de la plantilla; renombrarlo por el tipo de solicitud real.",
                )
            )

        # Anatomia cerrada
        extras = sorted(
            p.name + ("/" if p.is_dir() else "")
            for p in flujo.iterdir()
            if p.name not in PERMITIDOS_RAIZ_FLUJO and p.name not in IGNORAR and not p.name.startswith(".")
        )
        if extras:
            hallazgos.append(
                Hallazgo(
                    "ERROR",
                    "R2-anatomia",
                    f"{rel}: elementos fuera de la anatomia permitida: {', '.join(extras)}. "
                    "Aplica el test de independencia (references/03).",
                )
            )

        flow_py = flujo / "flow.py"
        if not flow_py.is_file():
            hallazgos.append(Hallazgo("ERROR", "R2-anatomia", f"{rel}: falta flow.py"))
        else:
            texto = leer(flow_py)
            if f'name="flujo_{flujo.name}"' not in texto and f"name='flujo_{flujo.name}'" not in texto:
                hallazgos.append(
                    Hallazgo("WARN", "nombrado", f"{rel}/flow.py: el name deberia ser 'flujo_{flujo.name}'.")
                )
            if "Flujo por defecto de la plantilla" in texto:
                hallazgos.append(
                    Hallazgo("WARN", "R1-renombrar", f"{rel}/flow.py: conserva la description de la plantilla.")
                )
            m = re.search(r"description=\((.*?)\)", texto, re.S) or re.search(r'description="(.*?)"', texto)
            if m:
                descripciones[flujo.name] = m.group(1)

        if not (flujo / "keys.py").is_file():
            hallazgos.append(Hallazgo("WARN", "R2-anatomia", f"{rel}: falta keys.py"))

        # Registro
        if f".{flujo.name}.flow" not in registro and f"{flujo.name}.flow" not in registro:
            hallazgos.append(
                Hallazgo("ERROR", "registro", f"{rel}: no esta registrado en flows/__init__.py (FLOW_BUILDERS).")
            )

        # Pasos
        steps_dir = flujo / "steps"
        pasos = sorted(p for p in steps_dir.glob("*.py") if p.name != "__init__.py") if steps_dir.is_dir() else []
        if not pasos:
            hallazgos.append(Hallazgo("WARN", "R4-pasos", f"{rel}: steps/ vacio o inexistente."))
        if len(pasos) > MAX_PASOS:
            nivel = "WARN" if flujo.name in adrs else "ERROR"
            detalle = "justificado en un ADR" if nivel == "WARN" else "sin ADR que lo justifique"
            hallazgos.append(
                Hallazgo(
                    nivel,
                    "R4-pasos",
                    f"{rel}: {len(pasos)} pasos (> {MAX_PASOS}), {detalle}. Dividir el flujo (references/03).",
                )
            )
        if steps_dir.is_dir():
            subdirs = [p.name for p in steps_dir.iterdir() if p.is_dir() and p.name not in IGNORAR]
            if subdirs:
                hallazgos.append(
                    Hallazgo("ERROR", "R2-anatomia", f"{rel}/steps: subcarpetas no permitidas: {', '.join(subdirs)}")
                )

        for paso in pasos:
            if es_paso_llm(paso) and not (flujo / "prompts" / f"{paso.stem}.md").is_file():
                hallazgos.append(
                    Hallazgo("WARN", "prompts", f"{rel}/steps/{paso.name}: paso LLM sin prompts/{paso.stem}.md")
                )

        # Imports entre flujos / hacia pipeline
        for modulo in flujo.rglob("*.py"):
            for destino in imports_relativos_a_flows(modulo, agente):
                if not destino:
                    continue
                if destino[0] == "flows" and len(destino) > 1 and destino[1] != flujo.name:
                    hallazgos.append(
                        Hallazgo(
                            "ERROR",
                            "R5-capas",
                            f"{modulo.relative_to(agente)} importa otro flujo: {'.'.join(destino)}",
                        )
                    )
                if destino[0] == "pipeline":
                    hallazgos.append(
                        Hallazgo("ERROR", "R5-capas", f"{modulo.relative_to(agente)} importa pipeline")
                    )

        # Tests espejo
        if not (raiz / "tests" / "unit" / "flows" / flujo.name).is_dir():
            hallazgos.append(Hallazgo("WARN", "tests", f"{rel}: falta tests/unit/flows/{flujo.name}/"))

    # Flujos registrados que no existen en disco
    for nombre in re.findall(r"from \.(\w+)\.flow import", registro):
        if not (flows_dir / nombre).is_dir():
            hallazgos.append(Hallazgo("ERROR", "registro", f"flows/__init__.py importa un flujo inexistente: {nombre}"))

    vacias = [n for n, d in descripciones.items() if len(d.strip().strip('"')) < 40]
    for nombre in vacias:
        hallazgos.append(
            Hallazgo("WARN", "description", f"flows/{nombre}: description muy corta; el router elige por ella.")
        )
    return hallazgos


def auditar(raiz: Path) -> list[Hallazgo]:
    agents_dir = raiz / "agents"
    if not agents_dir.is_dir():
        return [Hallazgo("ERROR", "estructura", f"No existe {agents_dir}; ¿es la raiz de un proyecto ADK?")]
    agentes = sorted(p for p in agents_dir.iterdir() if p.is_dir() and (p / "agent.py").is_file())
    if not agentes:
        return [Hallazgo("ERROR", "estructura", "No hay ningun agents/<agente>/agent.py")]

    hallazgos = auditar_nombre(raiz, agentes)
    if len(agentes) > 1:
        nombres = ", ".join(a.name for a in agentes)
        hallazgos.append(
            Hallazgo("WARN", "estructura", f"Hay {len(agentes)} agentes en agents/ ({nombres}); se espera uno por repo.")
        )
    for agente in agentes:
        tiene_orq = (agente / "orchestrator.py").is_file()
        tiene_flows = (agente / "flows").is_dir()
        if not tiene_orq and not tiene_flows:
            hallazgos.append(
                Hallazgo(
                    "WARN",
                    "patron-previo",
                    f"agents/{agente.name}: no deriva de adk-starter-template (sin orchestrator.py ni flows/). "
                    "Declarar no conformidad; migrar al patron por flujos solo si se solicita.",
                )
            )
            continue
        if not tiene_orq:
            hallazgos.append(Hallazgo("WARN", "estructura", f"agents/{agente.name}: falta orchestrator.py."))
        hallazgos.extend(auditar_flujos(raiz, agente))
    return hallazgos


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__)
        return 2
    raiz = Path(argv[1])
    hallazgos = auditar(raiz)
    orden = {"ERROR": 0, "WARN": 1, "INFO": 2}
    hallazgos.sort(key=lambda h: orden[h.nivel])
    print(f"Auditoria adk-flujos-cun: {raiz.resolve()}")
    if not hallazgos:
        print("  Sin hallazgos.")
    for h in hallazgos:
        print(f"  [{h.nivel}] ({h.regla}) {h.mensaje}")
    errores = sum(h.nivel == "ERROR" for h in hallazgos)
    avisos = sum(h.nivel == "WARN" for h in hallazgos)
    print(f"Resumen: {errores} error(es), {avisos} aviso(s).")
    return 1 if errores else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
