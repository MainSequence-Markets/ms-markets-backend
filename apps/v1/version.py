"""The Markets API's own version, and the ms-markets version it runs (ms-markets ADR 0069).

Main Sequence images run this repository from its checkout and never install it, so the
API's version is the one its ``pyproject.toml`` declares. ms-markets is installed from
PyPI at the version ``requirements.txt`` pins.
"""

from __future__ import annotations

import tomllib
from importlib.metadata import version
from pathlib import Path

PROJECT_NAME = "ms-markets-backend"
PYPROJECT = Path(__file__).resolve().parents[2] / "pyproject.toml"


def _declared_version() -> str:
    project = tomllib.loads(PYPROJECT.read_text(encoding="utf-8")).get("project", {})
    declared = project.get("version")
    if project.get("name") != PROJECT_NAME or not isinstance(declared, str) or not declared.strip():
        raise RuntimeError(f"{PYPROJECT} does not declare the {PROJECT_NAME} version.")
    return declared


API_VERSION = _declared_version()
MS_MARKETS_VERSION = version("ms-markets")

__all__ = ["API_VERSION", "MS_MARKETS_VERSION"]
