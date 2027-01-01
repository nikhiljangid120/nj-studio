"""Offline CLI and image checks for the six-frame preview."""

import sys
from types import ModuleType
from unittest.mock import Mock

import pytest
from PIL import Image

from engine.qa import previs_cli as cli


@pytest.mark.parametrize("frames", ["", "1, 2, 3, 4, 5, 6"])
def test_preview_grid(tmp_path, monkeypatch, frames):
    project = tmp_path / "demo"
    project.mkdir()
    monkeypatch.setattr(cli, "ENGINE_ROOT", tmp_path)
    monkeypatch.setattr(sys, "path", sys.path.copy())
    audit = ModuleType("engine.qa.verify_render")
    audit.audit_anti_slop_visual_quality = Mock(return_value=(True, None))
    monkeypatch.setitem(sys.modules, audit.__name__, audit)

    def render(project_dir, out_dir, indices, fps):
        assert project_dir == project
        assert fps == 10
        assert indices == ([1, 2, 3, 4, 5, 6] if frames else [6, 22, 39, 56, 74, 90])
        paths = []
        for index in indices:
            path = out_dir / f"{index}.png"
            Image.new("RGB", (8, 8), (index, 0, 0)).save(path)
            paths.append(path)
        return paths

    monkeypatch.setattr(cli, "render_previs_hyperframes", render)
    monkeypatch.setattr(sys, "argv", [
        "previs", "--project-dir", str(project), "--fps", "10", "--frames", frames,
    ])
    cli.main()

    with Image.open(tmp_path / "renders/demo/previs/previs_grid_3x2.png") as grid:
        assert grid.size == (1620, 1920)
        assert grid.getpixel((1350, 1440)) == (6 if frames else 90, 0, 0)
    audit.audit_anti_slop_visual_quality.assert_called_once()


def test_missing_remotion_entry(tmp_path):
    with pytest.raises(FileNotFoundError, match="Remotion entry not found"):
        cli.render_previs_remotion(tmp_path, "demo", tmp_path, [1])


def test_invalid_frames(tmp_path, monkeypatch):
    monkeypatch.setattr(sys, "argv", [
        "previs", "--project-dir", str(tmp_path), "--frames", "1,abc",
    ])
    with pytest.raises(ValueError, match="invalid literal"):
        cli.main()
