#!/usr/bin/env python3
"""Crea o completa la carpeta documental .ai-team/ de un proyecto.

Garantías:
  - Solo crea archivos que no existen (apertura exclusiva 'x'): nunca sobrescribe.
  - Nunca elimina nada.
  - Solo escribe dentro de <raíz>/.ai-team/.
  - Idempotente: ejecutarlo varias veces no duplica ni altera contenido existente.

Uso:
  python scaffold.py [--root RUTA] [--dry-run]

Códigos de salida: 0 = correcto, 2 = raíz no fiable (pasa --root), 3 = conflictos.
Solo usa la biblioteca estándar (Python >= 3.8; tomllib opcional).
"""
from __future__ import annotations

import argparse
import datetime as _dt
import json
import re
import subprocess
import sys
from pathlib import Path

TEMPLATES = Path(__file__).resolve().parent.parent / "templates" / "ai-team"
TARGET_DIR = ".ai-team"
PENDING_MARK = "PENDIENTE DE DEFINIR"

# Archivos cuya presencia indica la raíz de un proyecto.
ROOT_MARKERS = [
    "package.json", "pyproject.toml", "setup.py", "setup.cfg", "requirements.txt",
    "go.mod", "Cargo.toml", "pom.xml", "build.gradle", "build.gradle.kts",
    "composer.json", "Gemfile", "angular.json", "nest-cli.json", "deno.json",
]
# Archivos que conviene leer para completar context/ (se informan si existen).
CONTEXT_SOURCES = ROOT_MARKERS + [
    "README.md", "README", "CLAUDE.md", "AGENTS.md", "CONTRIBUTING.md",
    "tsconfig.json", ".editorconfig", ".prettierrc", ".prettierrc.json",
    "eslint.config.js", "eslint.config.mjs", ".eslintrc.json", "jest.config.js",
    "jest.config.ts", "vitest.config.ts", "pytest.ini", "tox.ini", "ruff.toml",
    ".pre-commit-config.yaml", "Dockerfile", "docker-compose.yml", "compose.yaml",
    "Makefile", ".env.example", ".github/workflows", ".gitlab-ci.yml", "docs",
]


def _git_toplevel(start: Path) -> Path | None:
    try:
        out = subprocess.run(
            ["git", "rev-parse", "--show-toplevel"], cwd=start,
            capture_output=True, text=True, timeout=10,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if out.returncode != 0 or not out.stdout.strip():
        return None
    return Path(out.stdout.strip()).resolve()


def detect_root(start: Path) -> tuple[Path, str]:
    """Devuelve (raíz, método). método ∈ git | marcador | cwd."""
    top = _git_toplevel(start)
    if top:
        return top, "git"
    for d in [start, *start.parents]:
        if any((d / m).exists() for m in ROOT_MARKERS):
            return d, "marcador"
    return start, "cwd"


def unsafe_root(root: Path) -> str | None:
    if root == Path(root.anchor):
        return "la raíz es la raíz del sistema de archivos"
    if root == Path.home().resolve():
        return "la raíz es el directorio personal del usuario"
    return None


def project_name(root: Path) -> str:
    pkg = root / "package.json"
    if pkg.is_file():
        try:
            name = json.loads(pkg.read_text(encoding="utf-8")).get("name")
            if isinstance(name, str) and name.strip():
                return name.strip()
        except (OSError, ValueError):
            pass
    py = root / "pyproject.toml"
    if py.is_file():
        try:
            import tomllib  # Python >= 3.11
            data = tomllib.loads(py.read_text(encoding="utf-8"))
            name = data.get("project", {}).get("name") or \
                data.get("tool", {}).get("poetry", {}).get("name")
            if isinstance(name, str) and name.strip():
                return name.strip()
        except Exception:  # noqa: BLE001 - nombre opcional, se usa el directorio
            pass
    return root.name


def render(text: str, values: dict[str, str]) -> str:
    for key, val in values.items():
        text = text.replace("{{" + key + "}}", val)
    return text


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except AttributeError:
            pass

    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", help="raíz del proyecto (por defecto se detecta)")
    ap.add_argument("--dry-run", action="store_true", help="solo informa, no escribe")
    args = ap.parse_args()

    if not TEMPLATES.is_dir():
        print(f"ERROR: no se encuentran las plantillas en {TEMPLATES}", file=sys.stderr)
        return 1

    if args.root:
        root, method = Path(args.root).expanduser().resolve(), "--root"
        if not root.is_dir():
            print(f"ERROR: --root no es un directorio: {root}", file=sys.stderr)
            return 2
    else:
        root, method = detect_root(Path.cwd().resolve())
        problem = unsafe_root(root)
        if problem or method == "cwd":
            reason = problem or "no hay repositorio git ni archivos de proyecto reconocibles"
            print(f"RAÍZ NO FIABLE: {root} ({reason}). Confirma la raíz y vuelve a "
                  f"ejecutar con --root <ruta>.", file=sys.stderr)
            return 2

    target = root / TARGET_DIR
    values = {
        "PROJECT_NAME": project_name(root),
        "FECHA": _dt.date.today().isoformat(),
    }

    created, existing, conflicts = [], [], []
    if target.exists() and not target.is_dir():
        conflicts.append(f"{TARGET_DIR} existe pero no es un directorio")
    else:
        for src in sorted(p for p in TEMPLATES.rglob("*") if p.is_file()):
            rel = src.relative_to(TEMPLATES).as_posix()
            dest = target / rel
            if dest.is_file():
                existing.append(rel)
                continue
            if dest.exists():
                conflicts.append(f"{rel} existe pero no es un archivo")
                continue
            inside = [p for p in dest.parents if p == target or target in p.parents]
            blocked = next((p for p in inside if p.exists() and not p.is_dir()), None)
            if blocked is not None:
                conflicts.append(f"{rel}: {blocked.relative_to(root).as_posix()} es un archivo")
                continue
            if not args.dry_run:
                content = render(src.read_text(encoding="utf-8"), values)
                dest.parent.mkdir(parents=True, exist_ok=True)
                try:
                    with open(dest, "x", encoding="utf-8", newline="\n") as fh:
                        fh.write(content)
                except FileExistsError:  # carrera: alguien lo creó entretanto
                    existing.append(rel)
                    continue
            created.append(rel)

    pending = []
    if target.is_dir():
        for f in sorted(target.rglob("*.md")):
            try:
                # Ignora menciones citadas (`PENDIENTE DE DEFINIR`), que explican la convención.
                text = f.read_text(encoding="utf-8", errors="replace")
                if re.search(r"(?<!`)" + PENDING_MARK + r"(?!`)", text):
                    pending.append(f.relative_to(target).as_posix())
            except OSError:
                pass

    sources = [s for s in CONTEXT_SOURCES if (root / s).exists()]

    tag = " (SIMULACIÓN: no se escribió nada)" if args.dry_run else ""
    print(f"RAÍZ: {root}  [detectada por: {method}]")
    print(f"PROYECTO: {values['PROJECT_NAME']}")
    print(f"DESTINO: {target}{tag}")
    print(f"\nCREADOS ({len(created)}):")
    print("\n".join(f"  + {r}" for r in created) or "  (ninguno)")
    print(f"\nYA EXISTÍAN, NO SE TOCARON ({len(existing)}):")
    print("\n".join(f"  = {r}" for r in existing) or "  (ninguno)")
    if conflicts:
        print(f"\nCONFLICTOS, NO SE TOCARON ({len(conflicts)}):")
        print("\n".join(f"  ! {c}" for c in conflicts))
    print(f"\nCON '{PENDING_MARK}' ({len(pending)}):")
    print("\n".join(f"  ? {r}" for r in pending) or "  (ninguno)")
    print("\nFUENTES DE CONTEXTO EN LA RAÍZ:")
    print("\n".join(f"  - {s}" for s in sources) or "  (ninguna)")
    print("\nJSON: " + json.dumps({
        "root": str(root), "method": method, "dry_run": args.dry_run,
        "created": created, "existing": existing, "conflicts": conflicts,
        "pending": pending, "context_sources": sources,
    }, ensure_ascii=False))
    return 3 if conflicts else 0


if __name__ == "__main__":
    sys.exit(main())
