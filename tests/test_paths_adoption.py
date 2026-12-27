"""Adoption coverage for ``engine/paths.py`` in its first two callers.

``engine/render_cli.py`` and ``engine/assets/index_local_vault.py``
used to hardcode ``Path(r".")`` as the workspace root, so they only
worked when launched from the repository root. These tests load both
scripts by path (matching tests/test_engine_paths.py) and verify they
now resolve through ``get_root()`` / ``get_assets_dir()`` /
``get_output_dir()``: the ``NJ_STUDIO_ROOT`` override wins, and the
default ignores the current working directory.

render_cli's previs/preprocess imports are stubbed: this suite is
about path resolution, not rendering, and must stay stdlib-only.
"""

import importlib.util
import json
import sys
import types
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
RENDER_CLI_PATH = REPO_ROOT / "engine" / "render_cli.py"
VAULT_PATH = REPO_ROOT / "engine" / "assets" / "index_local_vault.py"


def load_by_path(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def load_render_cli(monkeypatch):
    """Load render_cli with its render-only imports stubbed out."""
    previs = types.ModuleType("qa.previs_cli")
    previs.run_previs = lambda **kwargs: None
    velocity = types.ModuleType("preprocess.velocity_prep")
    velocity.precheck_project_clips = lambda proj: None
    for name, module in [
        ("qa", types.ModuleType("qa")),
        ("qa.previs_cli", previs),
        ("preprocess", types.ModuleType("preprocess")),
        ("preprocess.velocity_prep", velocity),
    ]:
        monkeypatch.setitem(sys.modules, name, module)
    return load_by_path("render_cli_under_test", RENDER_CLI_PATH)


def test_render_cli_root_honours_env_override(monkeypatch, tmp_path):
    monkeypatch.setenv("NJ_STUDIO_ROOT", str(tmp_path))
    render_cli = load_render_cli(monkeypatch)
    assert render_cli.ENGINE_ROOT == tmp_path.resolve()


def test_render_cli_root_ignores_cwd(monkeypatch, tmp_path):
    monkeypatch.delenv("NJ_STUDIO_ROOT", raising=False)
    monkeypatch.chdir(tmp_path)
    render_cli = load_render_cli(monkeypatch)
    assert render_cli.ENGINE_ROOT == REPO_ROOT


def test_render_cli_output_dir_follows_env_override(monkeypatch, tmp_path):
    monkeypatch.setenv("NJ_STUDIO_ROOT", str(tmp_path))
    render_cli = load_render_cli(monkeypatch)
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "render_cli.py",
            "--project-dir",
            str(tmp_path / "episode-project"),
            "--episode",
            "ep1",
        ],
    )
    # No --previs/--render/--verify: main() only creates the output dir.
    render_cli.main()
    assert (tmp_path / "renders" / "ep1").is_dir()


def test_vault_dirs_honour_env_override(monkeypatch, tmp_path):
    monkeypatch.setenv("NJ_STUDIO_ROOT", str(tmp_path))
    vault = load_by_path("index_local_vault_under_test", VAULT_PATH)
    root = tmp_path.resolve()
    assert vault.WORKSPACE_ROOT == root
    assert vault.ASSETS_DIR == root / "assets"
    assert vault.VAULT_DIR == root / "assets" / "vault"


def test_vault_dirs_ignore_cwd(monkeypatch, tmp_path):
    monkeypatch.delenv("NJ_STUDIO_ROOT", raising=False)
    monkeypatch.chdir(tmp_path)
    vault = load_by_path("index_local_vault_under_test", VAULT_PATH)
    assert vault.WORKSPACE_ROOT == REPO_ROOT
    assert vault.ASSETS_DIR == REPO_ROOT / "assets"


def test_index_vault_writes_under_env_override(monkeypatch, tmp_path):
    assets = tmp_path / "assets" / "textures"
    assets.mkdir(parents=True)
    (assets / "brick.png").write_bytes(b"not-really-a-png")
    monkeypatch.setenv("NJ_STUDIO_ROOT", str(tmp_path))
    monkeypatch.chdir(tmp_path.parent)
    vault = load_by_path("index_local_vault_under_test", VAULT_PATH)

    payload = vault.index_vault()

    assert payload["total_assets"] == 1
    assert payload["assets"][0]["relative_path"] == "assets/textures/brick.png"
    for index_file in [
        tmp_path / "assets" / "vault_index.json",
        tmp_path / "assets" / "vault" / "vault_index.json",
    ]:
        written = json.loads(index_file.read_text(encoding="utf-8"))
        assert written["total_assets"] == 1
