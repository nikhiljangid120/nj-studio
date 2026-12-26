"""Cross-platform filesystem paths for NJ Studio scripts.

Historically, engine scripts hardcoded ``Path(r".")`` as the workspace
root, which only works when the script is launched from the repository
root (and reads as Windows-only). This module is the single place that
resolves where things live:

- ``ROOT`` is the repository root, unless the ``NJ_STUDIO_ROOT``
  environment variable points somewhere else.
- ``ASSETS_DIR`` is ``ROOT / "assets"``.
- ``CACHE_DIR`` is ``ROOT / "cache"``.
- ``OUTPUT_DIR`` is ``ROOT / "renders"``, matching where
  ``engine/render_cli.py`` and ``engine/qa/previs_cli.py`` already
  write their output.

The module-level constants are resolved once at import time. Scripts
that need to react to a changed environment (or tests) can call the
``get_*`` functions instead, which re-read ``NJ_STUDIO_ROOT`` on every
call. Importing this module has no side effects: nothing is created on
disk, so callers stay in charge of ``mkdir``-ing what they use.
"""

import os
from pathlib import Path
from typing import Optional, Union

__all__ = [
    "ENV_VAR",
    "ROOT",
    "ASSETS_DIR",
    "CACHE_DIR",
    "OUTPUT_DIR",
    "get_root",
    "get_assets_dir",
    "get_cache_dir",
    "get_output_dir",
]

#: Environment variable that overrides the repository root.
ENV_VAR = "NJ_STUDIO_ROOT"

# engine/paths.py -> engine/ -> repository root.
_DEFAULT_ROOT = Path(__file__).resolve().parent.parent


def get_root() -> Path:
    """Return the NJ Studio root directory as an absolute ``Path``.

    ``NJ_STUDIO_ROOT`` wins when set to a non-empty value; ``~`` is
    expanded and a relative value is resolved against the current
    working directory. Otherwise the repository root (the parent of
    the ``engine`` package directory) is returned, regardless of the
    directory the script was launched from. The directory is not
    required to exist.
    """
    override = os.environ.get(ENV_VAR, "").strip()
    if override:
        return Path(override).expanduser().resolve()
    return _DEFAULT_ROOT


def get_assets_dir(root: Optional[Union[str, Path]] = None) -> Path:
    """Return ``<root>/assets``, defaulting ``root`` to :func:`get_root`."""
    base = Path(root) if root is not None else get_root()
    return base / "assets"


def get_cache_dir(root: Optional[Union[str, Path]] = None) -> Path:
    """Return ``<root>/cache``, defaulting ``root`` to :func:`get_root`."""
    base = Path(root) if root is not None else get_root()
    return base / "cache"


def get_output_dir(root: Optional[Union[str, Path]] = None) -> Path:
    """Return ``<root>/renders``, defaulting ``root`` to :func:`get_root`."""
    base = Path(root) if root is not None else get_root()
    return base / "renders"


ROOT = get_root()
ASSETS_DIR = get_assets_dir(ROOT)
CACHE_DIR = get_cache_dir(ROOT)
OUTPUT_DIR = get_output_dir(ROOT)
