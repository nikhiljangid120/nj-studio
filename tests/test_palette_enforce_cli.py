"""Exercise the palette CLI with synthetic pixels and no video tools."""

import importlib.util
import json
import sys
from pathlib import Path

import pytest


MODULE_PATH = Path(__file__).resolve().parents[1] / "engine/skills/palette_enforce/cli.py"
spec = importlib.util.spec_from_file_location("palette_enforce", MODULE_PATH)
cli = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cli)


def run_cli(tmp_path, monkeypatch, colors, pixel=None, missing=None):
    video = tmp_path / "input.mp4"
    theme = tmp_path / "tokens.json"
    report = tmp_path / "report.json"
    if missing != "input":
        video.touch()
    if missing != "theme":
        theme.write_text(json.dumps({"palette": colors}), encoding="utf-8")

    def frames(*args):
        assert pixel is not None, "invalid input should fail before sampling"
        try:
            import numpy as np
        except ImportError:
            # The pytest-only CI job has no media dependencies.
            monkeypatch.setattr(cli, "_sample_pixels", lambda frame: frame)
            return [[pixel]]
        return [np.array([[pixel]], dtype=np.uint8)]

    monkeypatch.setattr(cli, "sample_frames", frames)
    monkeypatch.setattr(sys, "argv", ["cli", "-i", str(video), "-t", str(theme), "-o", str(report)])
    with pytest.raises(SystemExit) as exc:
        cli.main()
    return exc.value.code, report


def test_allowed_short_hex_color(tmp_path, monkeypatch):
    code, report = run_cli(tmp_path, monkeypatch, {"ink": "#aBc"}, (170, 187, 204))
    assert code == 0
    result = json.loads(report.read_text(encoding="utf-8"))
    assert result["passed"] is True
    assert result["violations"] == []


def test_dark_pixel_is_far_from_white(tmp_path, monkeypatch):
    code, report = run_cli(tmp_path, monkeypatch, {"paper": "#ffffff"}, (0, 0, 0))
    assert code == 1
    result = json.loads(report.read_text(encoding="utf-8"))
    assert result["passed"] is False
    assert result["violations"] == [
        {"frame": 0, "pixel": [0, 0, 0], "nearestPalette": "#FFFFFF", "distance": 441.7}
    ]


@pytest.mark.parametrize("color", ["#GGG", "#12"])
def test_invalid_hex_fails_before_sampling(tmp_path, monkeypatch, capsys, color):
    code, report = run_cli(tmp_path, monkeypatch, {"ink": color})
    assert code == 2
    assert "color" in capsys.readouterr().err.lower()
    assert not report.exists()


@pytest.mark.parametrize("missing", ["input", "theme"])
def test_missing_file(tmp_path, monkeypatch, capsys, missing):
    code, report = run_cli(tmp_path, monkeypatch, {"ink": "#fff"}, missing=missing)
    assert code == 2
    assert f"{missing} not found" in capsys.readouterr().err.lower()
    assert not report.exists()
