#!/usr/bin/env python3
"""Detecta las sesiones de agentes de un proyecto en Herdr (`hc ls`).

Solo lee: ejecuta `hc ls --json` (o lee una salida guardada con --input, en JSON
o en el texto que muestra `hc ls` en una terminal) y nunca crea, cierra ni envía
nada a una sesión. El resultado sirve para proponer al dev las entradas de
.ai-team/team.yaml; los roles y capacidades los define el dev.

Una sesión pertenece al proyecto si su carpeta (`cwd`) está dentro de la raíz o
si su etiqueta `where` empieza por el nombre de la carpeta del proyecto.
Estados de agente que reporta Herdr: idle, working, done, blocked, error.

Uso:
  python detect_agents.py [--root RUTA] [--input ARCHIVO]

Imprime un resumen y una línea `JSON:`. Sale con 0 también si `hc` no existe
(hc_disponible: false); 1 solo ante errores de uso (p. ej. --input ilegible).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

# Programas que son terminales, no agentes.
SHELLS = {
    "powershell.exe", "powershell", "pwsh", "pwsh.exe", "cmd.exe", "cmd",
    "bash", "zsh", "sh", "fish", "nu", "wsl.exe",
}
ROW = re.compile(r"^\s*[●○◉◌•*]?\s*(?P<id>[A-Za-z0-9][\w/-]*)\s+(?P<rest>.+?)\s*$")


def _split_where(where: str) -> tuple[str, str]:
    project, _, label = (where or "").partition(" / ")
    return project.strip(), label.strip()


def parse_json(data: dict) -> list[dict]:
    """Filas de `hc ls --json`: {"terminals": [{address, agent, where, cwd, status, state, ...}]}."""
    rows = []
    for t in data.get("terminals", []):
        project, label = _split_where(t.get("where", ""))
        rows.append({
            "direccion": t.get("address", ""),
            "nombre": t.get("name") or None,
            "herramienta": t.get("agent", ""),
            "proyecto": project, "etiqueta": label,
            "cwd": t.get("cwd") or "",
            "estado": t.get("status") or "-",
            "vida": t.get("state") or "-",
            "etiquetas": t.get("labels") or {},
        })
    return rows


def parse_text(text: str) -> list[dict]:
    """Filas del texto de `hc ls` en una terminal (ID, AGENT, WHERE, STATUS)."""
    rows = []
    for line in text.splitlines():
        if not line.strip() or ("AGENT" in line and "STATUS" in line):
            continue
        if re.search(r"\bfinished hidden\b", line):
            continue
        m = ROW.match(line)
        if not m:
            continue
        cols = re.split(r"\s{2,}", m.group("rest"))
        if len(cols) < 3:
            continue
        project, label = _split_where(" ".join(cols[1:-1]))
        rows.append({
            "direccion": m.group("id"), "nombre": None,
            "herramienta": cols[0].strip(), "proyecto": project, "etiqueta": label,
            "cwd": "", "estado": cols[-1].strip(), "vida": "live", "etiquetas": {},
        })
    return rows


def parse(text: str) -> list[dict]:
    stripped = text.strip()
    if stripped.startswith("{"):
        try:
            return parse_json(json.loads(stripped))
        except ValueError:
            pass
    return parse_text(text)


def run_hc() -> tuple[bool, str, str]:
    """(disponible, salida, error)."""
    exe = shutil.which("hc")
    if not exe:
        return False, "", "no se encontró el comando `hc` en el PATH"
    try:
        out = subprocess.run([exe, "ls", "--json"], capture_output=True, text=True,
                             encoding="utf-8", errors="replace", timeout=15)
    except (OSError, subprocess.SubprocessError) as exc:
        return False, "", f"`hc ls --json` falló: {exc}"
    if out.returncode != 0:
        return False, out.stdout, (f"`hc ls --json` salió con código {out.returncode}: "
                                   f"{out.stderr.strip()}")
    return True, out.stdout, ""


def _inside(path: str, root: Path) -> bool:
    if not path:
        return False
    try:
        p = os.path.normcase(str(Path(path).resolve()))
    except OSError:
        return False
    r = os.path.normcase(str(root))
    return p == r or p.startswith(r.rstrip("\\/") + os.sep)


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except AttributeError:
            pass

    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", help="raíz del proyecto (por defecto, el directorio actual)")
    ap.add_argument("--input", help="leer la salida de `hc ls` (JSON o texto) de un archivo")
    args = ap.parse_args()

    root = Path(args.root or Path.cwd()).expanduser().resolve()
    project = root.name

    if args.input:
        try:
            text = Path(args.input).read_text(encoding="utf-8")
        except OSError as exc:
            print(f"ERROR: no se pudo leer --input: {exc}", file=sys.stderr)
            return 1
        available, error = True, ""
    else:
        available, text, error = run_hc()

    agents, ignored = [], []
    for row in parse(text) if available else []:
        mine = _inside(row["cwd"], root) or row["proyecto"].casefold() == project.casefold()
        if not mine:
            ignored.append({**row, "motivo": "otro proyecto"})
        elif row["herramienta"].casefold() in SHELLS:
            ignored.append({**row, "motivo": "terminal, no agente"})
        elif row["vida"] == "finished":
            ignored.append({**row, "motivo": "terminada"})
        else:
            agents.append(row)

    print(f"PROYECTO: {project}  ({root})")
    if not available:
        print(f"HC NO DISPONIBLE: {error}")
    print(f"\nAGENTES DETECTADOS ({len(agents)}):")
    print("\n".join(
        f"  + {a['direccion']}  {a['herramienta']}  nombre={a['nombre'] or '-'}  "
        f"({a['etiqueta'] or '-'})  {a['estado']}" for a in agents) or "  (ninguno)")
    print(f"\nIGNORADOS ({len(ignored)}):")
    print("\n".join(f"  - {i['direccion']}  {i['herramienta']}  [{i['motivo']}]"
                    for i in ignored) or "  (ninguno)")
    print("\nJSON: " + json.dumps({
        "proyecto": project, "raiz": str(root), "hc_disponible": available,
        "error": error or None, "agentes": agents, "ignorados": ignored,
    }, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
