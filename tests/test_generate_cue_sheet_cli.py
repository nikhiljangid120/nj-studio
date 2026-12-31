"""Exercise the cue-sheet CLI with synthetic Whisper words and beat markers.

The CLI has no storyboard/scenes input: it takes Whisper ``--words`` JSON
plus either ``--beats`` JSON or ``--duration`` with a ``--template``, and
writes a cue-sheet JSON file. The cases below map to valid input, empty
words/beats, and invalid JSON.
"""

import importlib.util
import json
import sys
from pathlib import Path

import pytest


MODULE_PATH = (
    Path(__file__).resolve().parents[1]
    / "engine" / "skills" / "generate_cue_sheet" / "cli.py"
)
spec = importlib.util.spec_from_file_location("generate_cue_sheet_cli", MODULE_PATH)
assert spec is not None and spec.loader is not None
cli = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cli)

WORDS = [
    {"word": "Stop", "start": 0.5, "end": 0.9},
    {"word": "now!", "start": 1.0, "end": 1.4},
    {"word": "Go", "start": 2.0, "end": 2.5},
]
BEATS = [
    {"beat": 1, "startFrame": 0, "endFrame": 90, "label": "Hook"},
    {"beat": 2, "startFrame": 90, "endFrame": 180, "label": "Body"},
]


def write_json(path, payload):
    path.write_text(json.dumps(payload), encoding="utf-8")
    return path


def run_cli(monkeypatch, capsys, *args):
    monkeypatch.setattr(sys, "argv", ["generate_cue_sheet", *args])
    cli.main()
    return capsys.readouterr()


def run_cli_expecting_exit(monkeypatch, capsys, expected_code, *args):
    monkeypatch.setattr(sys, "argv", ["generate_cue_sheet", *args])
    with pytest.raises(SystemExit) as exc:
        cli.main()
    assert exc.value.code == expected_code
    return capsys.readouterr()


def test_valid_words_and_beats_write_cue_sheet(tmp_path, monkeypatch, capsys):
    words = write_json(tmp_path / "words.json", {"words": WORDS})
    beats = write_json(tmp_path / "beats.json", BEATS)
    output = tmp_path / "cues.json"

    result = run_cli(
        monkeypatch, capsys,
        "--words", str(words), "--beats", str(beats),
        "--fps", "60", "--output", str(output),
    )

    assert not result.err
    assert "Beats: 2" in result.out
    assert "SFX cues: 6" in result.out
    assert "Duck points: 2" in result.out

    cue_sheet = json.loads(output.read_text(encoding="utf-8"))
    assert cue_sheet["fps"] == 60
    # No --duration given, so it is derived from the last beat's endFrame.
    assert cue_sheet["durationFrames"] == 180
    assert [beat["label"] for beat in cue_sheet["beats"]] == ["Hook", "Body"]

    # "Stop" at 0.5s/60fps is frame 30: whoosh leads by 2, stinger lands on
    # it; "now!" ends at frame 84 for the impact; transition closes the beat.
    assert [(cue["type"], cue["frame"]) for cue in cue_sheet["beats"][0]["sfxCues"]] == [
        ("whoosh_in", 28),
        ("stinger", 30),
        ("impact", 84),
        ("transition", 89),
    ]
    assert [(cue["type"], cue["frame"]) for cue in cue_sheet["beats"][1]["sfxCues"]] == [
        ("whoosh_in", 118),
        ("transition", 179),
    ]
    assert cue_sheet["musicDuckSchedule"] == [
        {"type": "duck", "startFrame": 28, "endFrame": 86, "duckDb": -14, "rampFrames": 3},
        {"type": "duck", "startFrame": 118, "endFrame": 152, "duckDb": -14, "rampFrames": 3},
    ]
    assert [cue["beat"] for cue in cue_sheet["sfxManifest"]] == [1, 1, 1, 1, 2, 2]


@pytest.mark.parametrize(
    ("template", "labels"),
    [
        ("talking_head", ["Hook", "Body A", "Body B", "CTA"]),
        ("list_loot", ["Item 5", "Item 4", "Item 3", "Item 2", "#1"]),
        ("generic", ["Section 1", "Section 2", "Section 3"]),
    ],
)
def test_valid_words_with_template_generate_beats(
    tmp_path, monkeypatch, capsys, template, labels
):
    # Bare-list words payload (the other accepted Whisper shape).
    words = write_json(tmp_path / "words.json", WORDS)
    output = tmp_path / "cues.json"

    result = run_cli(
        monkeypatch, capsys,
        "--words", str(words), "--duration", "600",
        "--template", template, "--output", str(output),
    )

    assert not result.err
    cue_sheet = json.loads(output.read_text(encoding="utf-8"))
    assert cue_sheet["durationFrames"] == 600
    assert [beat["label"] for beat in cue_sheet["beats"]] == labels
    beat_frames = 600 // len(labels)
    assert [(beat["startFrame"], beat["endFrame"]) for beat in cue_sheet["beats"]] == [
        (i * beat_frames, (i + 1) * beat_frames) for i in range(len(labels))
    ]


def test_empty_words_still_emit_beat_transitions(tmp_path, monkeypatch, capsys):
    words = write_json(tmp_path / "words.json", {"words": []})
    beats = write_json(tmp_path / "beats.json", {"beats": BEATS})
    output = tmp_path / "cues.json"

    result = run_cli(
        monkeypatch, capsys,
        "--words", str(words), "--beats", str(beats), "--output", str(output),
    )

    assert not result.err
    cue_sheet = json.loads(output.read_text(encoding="utf-8"))
    assert cue_sheet["durationFrames"] == 180
    assert [
        [(cue["type"], cue["frame"]) for cue in beat["sfxCues"]]
        for beat in cue_sheet["beats"]
    ] == [[("transition", 89)], [("transition", 179)]]
    assert cue_sheet["musicDuckSchedule"] == []
    assert all(beat["duckPoints"] == [] for beat in cue_sheet["beats"])


def test_empty_beats_with_duration_write_empty_cue_sheet(tmp_path, monkeypatch, capsys):
    words = write_json(tmp_path / "words.json", {"words": WORDS})
    beats = write_json(tmp_path / "beats.json", [])
    output = tmp_path / "cues.json"

    result = run_cli(
        monkeypatch, capsys,
        "--words", str(words), "--beats", str(beats),
        "--duration", "300", "--output", str(output),
    )

    assert not result.err
    assert "Beats: 0" in result.out
    assert json.loads(output.read_text(encoding="utf-8")) == {
        "fps": 60,
        "durationFrames": 300,
        "beats": [],
        "sfxManifest": [],
        "musicDuckSchedule": [],
    }


def test_empty_beats_without_duration_is_an_input_error(tmp_path, monkeypatch, capsys):
    words = write_json(tmp_path / "words.json", {"words": WORDS})
    beats = write_json(tmp_path / "beats.json", [])
    output = tmp_path / "cues.json"

    result = run_cli_expecting_exit(
        monkeypatch, capsys, 2,
        "--words", str(words), "--beats", str(beats), "--output", str(output),
    )

    assert not result.out
    assert "no beats" in result.err
    assert not output.exists()


@pytest.mark.parametrize("content", ["{not json", ""])
def test_invalid_words_json_is_an_input_error(tmp_path, monkeypatch, capsys, content):
    words = tmp_path / "words.json"
    words.write_text(content, encoding="utf-8")
    beats = write_json(tmp_path / "beats.json", BEATS)
    output = tmp_path / "cues.json"

    result = run_cli_expecting_exit(
        monkeypatch, capsys, 2,
        "--words", str(words), "--beats", str(beats), "--output", str(output),
    )

    assert not result.out
    assert "Invalid JSON" in result.err
    assert "words.json" in result.err
    assert not output.exists()


def test_invalid_beats_json_is_an_input_error(tmp_path, monkeypatch, capsys):
    words = write_json(tmp_path / "words.json", {"words": WORDS})
    beats = tmp_path / "beats.json"
    beats.write_text("[{\"beat\": 1},", encoding="utf-8")
    output = tmp_path / "cues.json"

    result = run_cli_expecting_exit(
        monkeypatch, capsys, 2,
        "--words", str(words), "--beats", str(beats), "--output", str(output),
    )

    assert not result.out
    assert "Invalid JSON" in result.err
    assert "beats.json" in result.err
    assert not output.exists()


def test_missing_words_file_is_an_input_error(tmp_path, monkeypatch, capsys):
    output = tmp_path / "cues.json"

    result = run_cli_expecting_exit(
        monkeypatch, capsys, 2,
        "--words", str(tmp_path / "missing.json"),
        "--duration", "600", "--output", str(output),
    )

    assert not result.out
    assert "Words file not found" in result.err
    assert not output.exists()


def test_neither_beats_nor_duration_is_an_input_error(tmp_path, monkeypatch, capsys):
    words = write_json(tmp_path / "words.json", {"words": WORDS})
    output = tmp_path / "cues.json"

    result = run_cli_expecting_exit(
        monkeypatch, capsys, 2,
        "--words", str(words), "--output", str(output),
    )

    assert not result.out
    assert "Either --beats or --duration must be provided" in result.err
    assert not output.exists()
