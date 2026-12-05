#!/usr/bin/env python3
"""Comprueba (solo lectura) el entorno del estándar multiagente de .ai-team/.

Informa de: versiones de Herdr (`hc`), Hermes y los CLI de agentes; si el core
de Herdr responde (`hc ls --json`); plantillas de Herdr instaladas; y dónde son
visibles las skills que el estándar exige a cada agente (por defecto
`spec-driven-dev` y `memoria`). No instala, no configura y no arranca nada.

Uso:
  python check_env.py [--root RUTA] [--skills spec-driven-dev,memoria]

Imprime un resumen y una línea `JSON:`. Sale con 0 si están Herdr y Hermes, y
con 4 si falta alguno de los dos (requisitos del estándar).
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

CLIS = ["hc", "hermes", "claude", "opencode", "gemini", "codex"]
REQUIRED = {"hc", "hermes"}
DEFAULT_SKILLS = ["spec-driven-dev", "memoria"]


def _run(argv: list[str], timeout: int = 20) -> tuple[int, str]:
    try:
        out = subprocess.run(argv, capture_output=True, text=True, encoding="utf-8",
                             errors="replace", timeout=timeout)
    except (OSError, subprocess.SubprocessError) as exc:
        return -1, str(exc)
    return out.returncode, (out.stdout or out.stderr).strip()


def cli_versions() -> dict[str, dict]:
    result = {}
    for name in CLIS:
        exe = shutil.which(name)
        if not exe:
            result[name] = {"instalado": False}
            continue
        code, text = _run([exe, "--version"])
        first = text.splitlines()[0] if text else ""
        result[name] = {"instalado": True, "ruta": exe,
                        "version": first if code == 0 else None,
                        "error": None if code == 0 else first or f"código {code}"}
    return result


def herdr_core() -> dict:
    exe = shutil.which("hc")
    if not exe:
        return {"responde": False, "error": "hc no instalado"}
    code, text = _run([exe, "ls", "--json"])
    if code != 0:
        return {"responde": False, "error": text.splitlines()[0] if text else f"código {code}"}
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
    locations = skill_locations(root)
    skills_map = {tool: {s: find_skill(dirs, s) for s in skills}
                  for tool, dirs in locations.items()}

    print("CLI:")
    for name, info in clis.items():
        mark = "+" if info["instalado"] else ("!" if name in REQUIRED else "-")
        detail = info.get("version") or info.get("error") or "no instalado"
        print(f"  {mark} {name:<9} {detail}")
    print(f"\nHERDR CORE: {'responde' if core['responde'] else 'NO responde'}"
          + (f" · {core.get('terminales_vivas')} terminales vivas" if core["responde"] else
             f" · {core.get('error')}"))
    tcount = sum(len(v) for v in templates.values())
    print(f"PLANTILLAS DE HERDR ({tcount}): "
          + (", ".join(f"{n}" for v in templates.values() for n in v) or "(ninguna)"))
    print("\nSKILLS EXIGIDAS:")
    for tool, found in skills_map.items():
        cells = ", ".join(f"{s}={'sí' if found[s] else 'no'}" for s in skills)
        print(f"  {tool:<24} {cells}")
    print("  (Una herramienta puede leer skills de otras carpetas; un «no» significa "
          "POR VERIFICAR en esa herramienta, no que falte.)")

    missing = sorted(n for n in REQUIRED if not clis[n]["instalado"])
    if missing:
        print(f"\nFALTAN REQUISITOS: {', '.join(missing)}")
    print("\nJSON: " + json.dumps({
        "raiz": str(root), "cli": clis, "herdr_core": core, "herdr_templates": templates,
        "skills": skills_map, "faltan_requisitos": missing,
    }, ensure_ascii=False))
    return 4 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
