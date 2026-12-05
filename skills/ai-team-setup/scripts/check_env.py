#!/usr/bin/env python3
"""Comprueba (solo lectura) el entorno del estándar multiagente de .ai-team/.

Informa de: herramientas base (git, node/npx), Herdr (`hc`), Hermes y los CLI de
agentes con su versión; si el core de Herdr responde; plantillas de Herdr; dónde
son visibles las skills exigidas (por defecto `spec-driven-dev` y `memoria`); y
si alguna herramienta tiene configurado el servidor MCP de memoria que usa la
skill `memoria`. Para cada cosa que falta indica cómo resolverla (detalle en
references/requirements.md). No instala, no configura y no arranca nada.

Uso:
  python check_env.py [--root RUTA] [--skills spec-driven-dev,memoria]

Imprime un resumen y una línea `JSON:`. Sale con 0 si están los requisitos
obligatorios (Herdr, Hermes y al menos un CLI de agente) y con 4 si falta alguno.
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

WINDOWS = platform.system() == "Windows"
GUIDE = "references/requirements.md"

# nombre -> (tipo, cómo instalarlo en Windows, en macOS/Linux)
TOOLS = {
    "git": ("base", "https://git-scm.com/downloads", "https://git-scm.com/downloads"),
    "node": ("base", "https://nodejs.org/ (incluye npx)", "https://nodejs.org/ (incluye npx)"),
    "hc": ("obligatorio",
           'powershell -c "irm https://releases.herdr.dev/core/install.ps1 | iex"',
           "curl -fsSL https://releases.herdr.dev/core/install.sh | sh"),
    "hermes": ("obligatorio",
               "iex (irm https://hermes-agent.nousresearch.com/install.ps1)  # luego: hermes setup",
               "curl -fsSL https://hermes-agent.nousresearch.com/install.sh | bash  # luego: hermes setup"),
    "claude": ("agente", "irm https://claude.ai/install.ps1 | iex",
               "curl -fsSL https://claude.ai/install.sh | bash"),
    "opencode": ("agente", "zip oficial de https://opencode.ai/docs (o: npm install -g @opencode/cli)",
                 "curl -fsSL https://opencode.ai/v2/install | bash"),
    "gemini": ("agente", "npm install -g @google/gemini-cli", "npm install -g @google/gemini-cli"),
    "codex": ("agente", "ver la documentación de Codex CLI", "ver la documentación de Codex CLI"),
}
DEFAULT_SKILLS = ["spec-driven-dev", "memoria"]
SKILL_REPOS = {
    "spec-driven-dev": "fabricaSoftwareCUN/fab-skills",
    "memoria": "fabricaSoftwareCUN/fab-skills",
    "ai-team-setup": "aristobulobricenoCUN/fab-soft-front-skills",
}
MEMORY_MARKERS = ("server-memory", "mcp-knowledge-graph", "memory-mcp")


def _run(argv: list[str], timeout: int = 20) -> tuple[int, str]:
    try:
        out = subprocess.run(argv, capture_output=True, text=True, encoding="utf-8",
                             errors="replace", timeout=timeout)
    except (OSError, subprocess.SubprocessError) as exc:
        return -1, str(exc)
    return out.returncode, (out.stdout or out.stderr).strip()


def _how(name: str) -> str:
    kind, win, unix = TOOLS[name]
    return win if WINDOWS else unix


def cli_versions() -> dict[str, dict]:
    result = {}
    for name, (kind, _, _) in TOOLS.items():
        exe = shutil.which(name)
        if not exe:
            result[name] = {"tipo": kind, "instalado": False, "como_resolver": _how(name)}
            continue
        code, text = _run([exe, "--version"])
        first = text.splitlines()[0] if text else ""
        result[name] = {"tipo": kind, "instalado": True, "ruta": exe,
                        "version": first if code == 0 else None,
                        "error": None if code == 0 else first or f"código {code}"}
    return result


def herdr_core() -> dict:
    exe = shutil.which("hc")
    if not exe:
        return {"responde": False, "error": "hc no instalado"}
    code, text = _run([exe, "ls", "--json"])
    if code != 0:
        return {"responde": False, "error": text.splitlines()[0] if text else f"código {code}",
                "como_resolver": "abre la app Herdr o ejecuta `hc server start` en una terminal normal"}
    try:
        data = json.loads(text)
    except ValueError:
        return {"responde": True, "terminales_vivas": None}
    terms = data.get("terminals", [])
    return {"responde": True, "terminales_vivas": len(terms),
            "agentes": sorted({t.get("agent", "") for t in terms} - {""})}


def _env_path(var: str, *parts: str) -> Path | None:
    base = os.environ.get(var)
    return Path(base, *parts) if base else None


def herdr_templates() -> dict:
    dirs = [Path.home() / ".config" / "herdr-core" / "templates",
            _env_path("APPDATA", "herdr-core", "templates")]
    found = {}
    for d in (d for d in dirs if d):
        if d.is_dir():
            found[str(d)] = sorted(p.stem for p in d.glob("*.md"))
    return found


def skill_locations(root: Path) -> dict[str, list[Path]]:
    """Carpetas de skills de cada herramienta (globales y del proyecto)."""
    home = Path.home()
    hermes = [d for d in (_env_path("LOCALAPPDATA", "hermes", "skills"),
                          home / ".hermes" / "skills") if d]
    return {
        "compartidas (~/.agents)": [home / ".agents" / "skills", root / ".agents" / "skills"],
        "claude-code": [home / ".claude" / "skills", root / ".claude" / "skills"],
        "hermes": hermes + [root / ".hermes" / "skills"],
        "opencode": [home / ".config" / "opencode" / "skill",
                     home / ".config" / "opencode" / "skills",
                     root / ".opencode" / "skill", root / ".opencode" / "skills"],
    }


def find_skill(dirs: list[Path], skill: str) -> list[str]:
    hits = []
    for d in dirs:
        if not d.is_dir():
            continue
        direct = d / skill / "SKILL.md"
        if direct.is_file():
            hits.append(str(direct))
            continue
        # Un nivel más (p. ej. hermes/skills/<categoría>/<skill>/SKILL.md).
        hits += [str(p) for p in d.glob(f"*/{skill}/SKILL.md")]
    return hits


def memory_mcp(root: Path) -> dict[str, bool | None]:
    """¿Tiene cada herramienta un servidor MCP de memoria? None = config no encontrada."""
    home = Path.home()
    configs = {
        "claude-code": [home / ".claude.json", root / ".mcp.json"],
        "opencode": [home / ".config" / "opencode" / "opencode.json",
                     home / ".config" / "opencode" / "opencode.jsonc", root / "opencode.json"],
        "hermes": [d for d in (_env_path("LOCALAPPDATA", "hermes", "config.yaml"),
                               home / ".hermes" / "config.yaml") if d],
    }
    result: dict[str, bool | None] = {}
    for tool, files in configs.items():
        seen, hit = False, False
        for f in files:
            if not f.is_file():
                continue
            seen = True
            try:
                text = f.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            # Solo se buscan marcadores del paquete; no se lee ni muestra nada más.
            if any(m in text for m in MEMORY_MARKERS):
                hit = True
        result[tool] = hit if seen else None
    return result


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except AttributeError:
            pass

    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", help="raíz del proyecto (por defecto, el directorio actual)")
    ap.add_argument("--skills", default=",".join(DEFAULT_SKILLS),
                    help="skills exigidas, separadas por comas")
    args = ap.parse_args()
    root = Path(args.root or Path.cwd()).expanduser().resolve()
    skills = [s.strip() for s in args.skills.split(",") if s.strip()]

    clis = cli_versions()
    core = herdr_core()
    templates = herdr_templates()
    skills_map = {tool: {s: find_skill(dirs, s) for s in skills}
                  for tool, dirs in skill_locations(root).items()}
    memory = memory_mcp(root)
    agents_installed = [n for n, i in clis.items() if i["tipo"] == "agente" and i["instalado"]]

    # Qué falta y cómo resolverlo, en orden de instalación.
    todo: list[dict] = []
    for name, info in clis.items():
        if info["tipo"] in ("base", "obligatorio") and not info["instalado"]:
            todo.append({"falta": name, "obligatorio": info["tipo"] == "obligatorio",
                         "como_resolver": info["como_resolver"]})
    if not agents_installed:
        todo.append({"falta": "un CLI de agente", "obligatorio": True,
                     "como_resolver": "instala al menos uno: " + "; ".join(
                         f"{n}: {_how(n)}" for n in ("claude", "opencode", "gemini"))})
    if clis["hc"]["instalado"] and not core["responde"]:
        todo.append({"falta": "core de Herdr respondiendo", "obligatorio": True,
                     "como_resolver": core.get("como_resolver", core.get("error", ""))})
    for s in skills:
        if not any(found[s] for found in skills_map.values()):
            repo = SKILL_REPOS.get(s, "<owner/repo>")
            todo.append({"falta": f"skill {s}", "obligatorio": True,
                         "como_resolver": f"npx skills add {repo}"})
    if "memoria" in skills and not any(memory.values()):
        todo.append({"falta": "servidor MCP de memoria (para la skill memoria)",
                     "obligatorio": False,
                     "como_resolver": f"configura @modelcontextprotocol/server-memory en cada "
                                      f"herramienta (ver {GUIDE}, sección 6)"})
    if not any(templates.values()):
        todo.append({"falta": "plantillas de Herdr", "obligatorio": False,
                     "como_resolver": "tras crear .ai-team/, copia .ai-team/herdr/templates/*.md a "
                                      + ("%APPDATA%\\herdr-core\\templates\\" if WINDOWS
                                         else "~/.config/herdr-core/templates/")})

    print(f"PYTHON: {platform.python_version()} (sin Python, la skill usa la revisión manual de {GUIDE})")
    print("\nHERRAMIENTAS:")
    for name, info in clis.items():
        mark = "+" if info["instalado"] else ("!" if info["tipo"] == "obligatorio" else "-")
        detail = info.get("version") or info.get("error") or "no instalado"
        print(f"  {mark} {name:<9} [{info['tipo']}] {detail}")
    print(f"\nHERDR CORE: {'responde' if core['responde'] else 'NO responde'}"
          + (f" · {core.get('terminales_vivas')} terminales vivas" if core["responde"] else
             f" · {core.get('error')}"))
    tcount = sum(len(v) for v in templates.values())
    print(f"PLANTILLAS DE HERDR ({tcount}): "
          + (", ".join(n for v in templates.values() for n in v) or "(ninguna)"))
    print("\nSKILLS EXIGIDAS:")
    for tool, found in skills_map.items():
        cells = ", ".join(f"{s}={'sí' if found[s] else 'no'}" for s in skills)
        print(f"  {tool:<24} {cells}")
    print("  (Una herramienta puede leer skills de otras carpetas; un «no» en una sola "
          "herramienta es POR VERIFICAR, no que falte.)")
    print("\nMCP DE MEMORIA (skill memoria): " + ", ".join(
        f"{t}={'sí' if v else ('no' if v is False else 'sin config')}" for t, v in memory.items()))

    print(f"\nQUÉ FALTA Y CÓMO RESOLVERLO ({len(todo)}):")
    if todo:
        for item in todo:
            tag = "OBLIGATORIO" if item["obligatorio"] else "recomendado"
            print(f"  ? [{tag}] {item['falta']}\n      → {item['como_resolver']}")
        print(f"  Detalle y orden de instalación: {GUIDE}")
    else:
        print("  (nada)")

    missing = sorted(i["falta"] for i in todo if i["obligatorio"])
    print("\nJSON: " + json.dumps({
        "raiz": str(root), "python": platform.python_version(), "herramientas": clis,
        "herdr_core": core, "herdr_templates": templates, "skills": skills_map,
        "mcp_memoria": memory, "pendientes": todo, "faltan_requisitos": missing,
    }, ensure_ascii=False))
    return 4 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
