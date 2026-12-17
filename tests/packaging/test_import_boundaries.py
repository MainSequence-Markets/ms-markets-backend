"""The API imports the ms-markets packages it serves, and nothing else of ms-markets.

``apps`` serves ``msm``, ``msm_portfolios`` and ``msm_pricing``. It never imports the
migrations or the command line: the migration Job names the migration provider, and
operators run the command line. The jobs import no API module, so a Job never starts the
API's runtime.
"""

from __future__ import annotations

import ast
from collections.abc import Iterator
from pathlib import Path

REPOSITORY = Path(__file__).resolve().parents[2]
MS_MARKETS = frozenset({"msm", "msm_portfolios", "msm_pricing", "msm_migrations", "msm_cli"})
ALLOWED = {
    "apps": frozenset({"msm", "msm_portfolios", "msm_pricing"}),
    "api": frozenset(),
    "jobs": frozenset({"msm"}),
}
FORBIDDEN_FIRST_PARTY = {"apps": frozenset(), "api": frozenset(), "jobs": frozenset({"apps", "api"})}


def _imported_modules(path: Path) -> Iterator[str]:
    for node in ast.walk(ast.parse(path.read_text(), str(path))):
        if isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            yield node.module
        elif isinstance(node, ast.Import):
            yield from (alias.name for alias in node.names)


def test_each_directory_imports_only_the_ms_markets_packages_it_serves() -> None:
    offenders = []
    for directory, allowed in ALLOWED.items():
        for path in sorted((REPOSITORY / directory).rglob("*.py")):
            imported = {module.split(".")[0] for module in _imported_modules(path)}
            extra = (imported & MS_MARKETS) - allowed
            extra |= imported & FORBIDDEN_FIRST_PARTY[directory]
            if extra:
                offenders.append(f"{path.relative_to(REPOSITORY)}: {sorted(extra)}")

    assert offenders == []
