import json
import sys

import pytest

from engine.skills.render_audit import cli


@pytest.mark.parametrize(("audio_start", "passed"), [(40, True), (60, False)])
def test_cli_reports_av_sync_at_the_50ms_boundary(monkeypatch, tmp_path, audio_start, passed):
    input_path = tmp_path / "render.mp4"
    input_path.write_bytes(b"fixture")
    report_path = tmp_path / "report.json"
    streams = {
        "streams": [
            {"codec_type": "video", "start_pts": 0, "time_base": "1/1000"},
            {"codec_type": "audio", "start_pts": audio_start, "time_base": "1/1000"},
        ]
    }
    monkeypatch.setattr(cli, "run_ffprobe", lambda *_: streams)
    monkeypatch.setattr(
        sys,
        "argv",
        ["render-audit", "--input", str(input_path), "--gates", "1", "--output", str(report_path)],
    )

    with pytest.raises(SystemExit) as stopped:
        cli.main()

    data = json.loads(report_path.read_text(encoding="utf-8"))
    assert stopped.value.code == (0 if passed else 1)
    assert data["overall"] == ("PASS" if passed else "FAIL")
    assert data["gates"] == [
        {
            "gate": 1,
            "name": "A/V Sync",
            "driftMs": float(audio_start),
            "passed": passed,
            "details": f"Video start: 0.000s, Audio start: {audio_start / 1000:.3f}s",
        }
    ]


def test_loudness_gate_parses_ffmpeg_measurements(monkeypatch, tmp_path):
    monkeypatch.setattr(
        cli,
        "run_ffmpeg",
        lambda *_: '{"input_i":"-14.0","input_tp":"-1.2"}',
    )

    result = cli.gate_loudness(tmp_path / "render.mp4")

    assert result["passed"] is True
    assert result["integratedLufs"] == -14.0
    assert result["truePeakDb"] == -1.2


def test_cli_rejects_a_missing_input(monkeypatch, tmp_path, capsys):
    missing = tmp_path / "missing.mp4"
    monkeypatch.setattr(sys, "argv", ["render-audit", "--input", str(missing)])

    with pytest.raises(SystemExit) as stopped:
        cli.main()

    assert stopped.value.code == 2
    assert f"Error: Input not found: {missing}" in capsys.readouterr().err
