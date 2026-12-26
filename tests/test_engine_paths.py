"""Unit coverage for the cross-platform ``engine/paths.py`` helper.

The helper is stdlib-only, so it is loaded by path (matching
tests/test_tts_normalizer.py) and exercised against temporary
directories. No media, network, or third-party install is required.
"""

import importlib.util
from pathlib import Path

import pytest


REPO_ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = REPO_ROOT / "engine" / "paths.py"


def load_paths():
    """Load a fresh copy of engine/paths.py (re-reads the environment)."""
    spec = importlib.util.spec_from_file_location("engine_paths", MODULE_PATH)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


paths = load_paths()


def test_default_root_is_repo_root(monkeypatch):
    monkeypatch.delenv("NJ_STUDIO_ROOT", raising=False)
    assert paths.get_root() == REPO_ROOT


def test_default_root_ignores_cwd(monkeypatch, tmp_path):
    monkeypatch.delenv("NJ_STUDIO_ROOT", raising=False)
    monkeypatch.chdir(tmp_path)
    assert paths.get_root() == REPO_ROOT


@pytest.mark.parametrize("value", ["", "   "])
def test_blank_override_falls_back_to_default(monkeypatch, value):
    monkeypatch.setenv("NJ_STUDIO_ROOT", value)
    assert paths.get_root() == REPO_ROOT


def test_env_override_absolute(monkeypatch, tmp_path):
    monkeypatch.setenv("NJ_STUDIO_ROOT", str(tmp_path))
    assert paths.get_root() == tmp_path.resolve()


def test_env_override_relative_resolves_against_cwd(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("NJ_STUDIO_ROOT", "studio")
    assert paths.get_root() == (tmp_path / "studio").resolve()


def test_env_override_expands_user(monkeypatch):
    monkeypatch.setenv("NJ_STUDIO_ROOT", "~/nj-studio-paths-test")
    assert paths.get_root() == (Path.home() / "nj-studio-paths-test").resolve()


def test_subdirs_follow_env_override(monkeypatch, tmp_path):
    monkeypatch.setenv("NJ_STUDIO_ROOT", str(tmp_path))
    root = tmp_path.resolve()
    assert paths.get_assets_dir() == root / "assets"
    assert paths.get_cache_dir() == root / "cache"
    assert paths.get_output_dir() == root / "renders"


def test_subdirs_accept_explicit_root(tmp_path):
    assert paths.get_assets_dir(tmp_path) == tmp_path / "assets"
    assert paths.get_cache_dir(str(tmp_path)) == tmp_path / "cache"
    assert paths.get_output_dir(tmp_path) == tmp_path / "renders"


def test_module_constants_are_absolute_paths(monkeypatch):
    monkeypatch.delenv("NJ_STUDIO_ROOT", raising=False)
    fresh = load_paths()
    for constant in (fresh.ROOT, fresh.ASSETS_DIR, fresh.CACHE_DIR, fresh.OUTPUT_DIR):
        assert isinstance(constant, Path)
        assert constant.is_absolute()
    assert fresh.ROOT == REPO_ROOT
    assert fresh.ASSETS_DIR == fresh.ROOT / "assets"
    assert fresh.CACHE_DIR == fresh.ROOT / "cache"
    assert fresh.OUTPUT_DIR == fresh.ROOT / "renders"


def test_module_constants_honor_env_override(monkeypatch, tmp_path):
    monkeypatch.setenv("NJ_STUDIO_ROOT", str(tmp_path))
    fresh = load_paths()
    root = tmp_path.resolve()
    assert fresh.ROOT == root
    assert fresh.ASSETS_DIR == root / "assets"
    assert fresh.CACHE_DIR == root / "cache"
    assert fresh.OUTPUT_DIR == root / "renders"
