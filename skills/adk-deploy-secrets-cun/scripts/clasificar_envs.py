"""Clasifica las variables de un deploy.yml de agente ADK en SECRET o VAR.

Uso:
    python clasificar_envs.py <raiz-del-proyecto> [--workflow RUTA]

Solo lectura: no modifica archivos, no lee `.env` y nunca imprime valores.
Solo lista NOMBRES de variables referenciadas como ``${{ vars.X }}`` o
``${{ secrets.X }}`` en el workflow.

Codigo de salida:
    0  ninguna clave SECRET se lee desde ``vars``.
    1  hay claves SECRET que todavia se leen desde ``vars`` (hay que migrarlas).
    2  error de uso (no existe el workflow).
"""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

# Sufijos que indican credencial (ver references/regla-clasificacion.md).
_SUFIJOS_SECRET = re.compile(
    r'(^|_)(KEY|API_KEY|APIKEY|TOKEN|SECRET|CLIENT_SECRET|PASS|PASSWORD|PWD'
    r'|USER|USERNAME|CREDENTIAL|CREDENTIALS|PRIVATE_KEY|SA_KEY)$'
)

# Claves que no tienen un sufijo de credencial pero se tratan como secreto.
_SECRET_EXPLICITAS = {
    'ZOHO_MCP_URL',  # la ruta lleva la clave del portal MCP
    'ZOHO_ORG_ID',  # identificador de tenant protegido
}

_REF = re.compile(r'\$\{\{\s*(vars|secrets)\.([A-Za-z0-9_]+)\s*\}\}')
_STEP = re.compile(r'^\s*-\s*name:\s*(.+?)\s*$')


@dataclass
class Clave:
    nombre: str
    origenes: set[str] = field(default_factory=set)
    lineas: list[int] = field(default_factory=list)
    pasos: set[str] = field(default_factory=set)

    @property
    def propuesta(self) -> str:
        if self.nombre in _SECRET_EXPLICITAS or _SUFIJOS_SECRET.search(self.nombre):
            return 'SECRET'
        # Lo que ya esta en secrets no se baja a vars.
        if self.origenes == {'secrets'}:
            return 'SECRET'
        return 'VAR'

    @property
    def pendiente(self) -> bool:
        return self.propuesta == 'SECRET' and 'vars' in self.origenes


def analizar(workflow: Path) -> dict[str, Clave]:
    claves: dict[str, Clave] = {}
    paso_actual = '(nivel superior)'
    for numero, linea in enumerate(
        workflow.read_text(encoding='utf-8').splitlines(), start=1
    ):
        if linea.lstrip().startswith('#'):
            continue  # comentarios: ejemplos como `${{ vars.X }}` no cuentan
        paso = _STEP.match(linea)
        if paso:
            paso_actual = paso.group(1).strip('\'"')
        for origen, nombre in _REF.findall(linea):
            clave = claves.setdefault(nombre, Clave(nombre))
            clave.origenes.add(origen)
            clave.lineas.append(numero)
            clave.pasos.add(paso_actual)
    return claves


def imprimir(claves: dict[str, Clave], workflow: Path) -> None:
    print(f'Workflow: {workflow}')
    print()
    encabezado = f'{"CLAVE":<36} {"ACTUAL":<14} {"PROPUESTA":<9} LINEAS'
    print(encabezado)
    print('-' * len(encabezado))
    orden = sorted(
        claves.values(), key=lambda c: (not c.pendiente, c.propuesta, c.nombre)
    )
    for c in orden:
        actual = '+'.join(sorted(c.origenes))
        marca = '  <- MIGRAR' if c.pendiente else ''
        lineas = ','.join(str(n) for n in c.lineas)
        print(f'{c.nombre:<36} {actual:<14} {c.propuesta:<9} {lineas}{marca}')

    pendientes = [c for c in orden if c.pendiente]
    print()
    if not pendientes:
        print('OK: ninguna clave SECRET se lee desde vars.')
        return
    print(f'Pendientes de migrar a secrets ({len(pendientes)}):')
    for c in pendientes:
        print(f'  - {c.nombre}  (pasos: {"; ".join(sorted(c.pasos))})')


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('raiz', type=Path, help='Raiz del proyecto ADK')
    parser.add_argument(
        '--workflow',
        type=Path,
        default=None,
        help='Ruta del workflow (default: .github/workflows/deploy.yml)',
    )
    args = parser.parse_args()

    workflow = args.workflow or args.raiz / '.github' / 'workflows' / 'deploy.yml'
    if not workflow.is_file():
        print(f'ERROR: no existe {workflow}', file=sys.stderr)
        return 2

    claves = analizar(workflow)
    imprimir(claves, workflow)
    return 1 if any(c.pendiente for c in claves.values()) else 0


if __name__ == '__main__':
    sys.exit(main())
