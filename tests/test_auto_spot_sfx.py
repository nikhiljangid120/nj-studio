"""Unit tests for SFX spotting, without a local SFX vault or ffmpeg.

The bucket pools are stubbed with synthetic paths for ``spot_sfx_cues`` and
with temporary files for ``build_bucket_pools``, so no media pack is needed.
"""

import importlib.util
import json
from pathlib import Path

import pytest


MODULE_PATH = Path(__file__).resolve().parents[1] / "engine" / "audio" / "auto_spot_sfx.py"
spec = importlib.util.spec_from_file_location("auto_spot_sfx", MODULE_PATH)
assert spec is not None and spec.loader is not None
spotter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(spotter)

BUCKETS = ["shutter_whip", "paper_flip_tear", "mechanical_ui_tick", "sub_bass_riser"]


def make_pools(**overrides):
    pools = {bucket: [] for bucket in BUCKETS}
    pools.update(overrides)
    return pools


def stub_pools(monkeypatch, pools):
    monkeypatch.setattr(spotter, "build_bucket_pools", lambda: pools)
    return pools


def write_json(path, payload):
    path.write_text(json.dumps(payload), encoding="utf-8")
    return path


@pytest.mark.parametrize(
    ("label", "expected"),
    [
        ("paper headline reveal", "paper_flip_tear"),
        ("PAPER dossier collage", "paper_flip_tear"),
        ("3d bass drop", "sub_bass_riser"),
        ("countdown slam", "sub_bass_riser"),
        ("camera whip zoom", "shutter_whip"),
        ("flash transition cut", "shutter_whip"),
        ("terminal ui click", "mechanical_ui_tick"),
        ("data counter glitch", "mechanical_ui_tick"),
        # When several triggers appear, the earliest bucket check wins.
        ("paper headline over a bass drop", "paper_flip_tear"),
        ("bass impact with a camera whip", "sub_bass_riser"),
        ("whip zoom into a ui terminal", "shutter_whip"),
    ],
)
def test_classify_event_bucket_matches_triggers(label, expected):
    assert spotter.classify_event_bucket(label, 0) == expected


@pytest.mark.parametrize("idx", range(6))
def test_classify_event_bucket_fallback_cycles_by_index(idx):
    fallback = ["shutter_whip", "mechanical_ui_tick", "paper_flip_tear", "sub_bass_riser"]
    assert spotter.classify_event_bucket("plain scene", idx) == fallback[idx % len(fallback)]


def test_build_bucket_pools_matches_filenames_and_skips_tiny_files(tmp_path, monkeypatch):
    vault = tmp_path / "vault"
    vault.mkdir()
    for name in (
        "camera_whoosh.wav",
        "paper_flip.wav",
        "keyboard_click.wav",
        "bass_boom.wav",
        "mystery.wav",
    ):
        (vault / name).write_bytes(b"x" * 501)
    # 500 bytes is the cutoff: this file must not enter any pool.
    (vault / "tiny_camera.wav").write_bytes(b"x" * 500)

    monkeypatch.setattr(spotter, "SFX_MANIFEST_PATH", tmp_path / "missing_manifest.json")
    # Listing the same root twice must not duplicate its files.
    monkeypatch.setattr(spotter, "SFX_VAULT_ROOTS", [vault, vault])

    pools = spotter.build_bucket_pools()

    assert {bucket: sorted(p.name for p in paths) for bucket, paths in pools.items()} == {
        "shutter_whip": ["camera_whoosh.wav"],
        "paper_flip_tear": ["paper_flip.wav"],
        # Unmatched names fall back to the mechanical bucket.
        "mechanical_ui_tick": ["keyboard_click.wav", "mystery.wav"],
        "sub_bass_riser": ["bass_boom.wav"],
    }


def test_build_bucket_pools_uses_manifest_categories(tmp_path, monkeypatch):
    vault = tmp_path / "vault"
    vault.mkdir()
    entries = {}
    for category, name in (
        ("whoosh", "one.wav"),
        ("paper", "two.wav"),
        ("boom", "three.wav"),
        ("misc", "four.wav"),
    ):
        path = vault / name
        path.write_bytes(b"x" * 501)
        entries[category] = [{"path": str(path)}]
    tiny = vault / "tiny.wav"
    tiny.write_bytes(b"x" * 500)
    entries["whoosh"].append({"path": str(tiny)})
    entries["whoosh"].append({"path": str(vault / "missing.wav")})
    entries["whoosh"].append({"path": ""})

    manifest = write_json(tmp_path / "sfx_manifest.json", {"categories": entries})
    monkeypatch.setattr(spotter, "SFX_MANIFEST_PATH", manifest)
    monkeypatch.setattr(spotter, "SFX_VAULT_ROOTS", [])

    pools = spotter.build_bucket_pools()

    assert {bucket: [p.name for p in paths] for bucket, paths in pools.items()} == {
        "shutter_whip": ["one.wav"],
        "paper_flip_tear": ["two.wav"],
        "mechanical_ui_tick": ["four.wav"],
        "sub_bass_riser": ["three.wav"],
    }


def test_storyboard_triggers_pick_their_buckets(tmp_path, monkeypatch):
    stub_pools(
        monkeypatch,
        make_pools(
            shutter_whip=[Path("/vault/whoosh_a.wav")],
            paper_flip_tear=[Path("/vault/paper_a.wav")],
            mechanical_ui_tick=[Path("/vault/click_a.wav")],
            sub_bass_riser=[Path("/vault/boom_a.wav")],
        ),
    )
    storyboard = write_json(
        tmp_path / "storyboard.json",
        {
            "scenes": [
                {"startTime": 1.0, "title": "paper headline"},
                {"startTime": 2.0, "title": "camera whip"},
                {"startTime": 3.0, "title": "bass drop"},
                {"startTime": 4.0, "title": "terminal ui"},
            ]
        },
    )

    payload = spotter.spot_sfx_cues(storyboard_path=storyboard, duration_sec=6.0, fps=60)

    assert payload["total_cues"] == 4
    assert [cue["bucket"] for cue in payload["cues"]] == [
        "paper_flip_tear",
        "shutter_whip",
        "sub_bass_riser",
        "mechanical_ui_tick",
    ]
    # Cues land 0.04s ahead of their scene (the J-cut lead).
    assert [cue["time_sec"] for cue in payload["cues"]] == [0.96, 1.96, 2.96, 3.96]
    assert [cue["frame"] for cue in payload["cues"]] == [58, 118, 178, 238]
    assert [Path(cue["path"]).name for cue in payload["cues"]] == [
        "paper_a.wav",
        "whoosh_a.wav",
        "boom_a.wav",
        "click_a.wav",
    ]
    assert [cue["gain_db"] for cue in payload["cues"]] == [-10.0, -11.0, -9.5, -12.0]
    assert payload["buckets_available"] == {bucket: 1 for bucket in BUCKETS}


def test_word_and_peak_triggers(tmp_path, monkeypatch):
    stub_pools(
        monkeypatch,
        make_pools(
            mechanical_ui_tick=[Path("/vault/click_a.wav"), Path("/vault/click_b.wav")],
            sub_bass_riser=[Path("/vault/boom_a.wav")],
        ),
    )
    words = write_json(
        tmp_path / "words.json",
        [
            {"word": "hello", "start": 0.5},
            {"word": "million", "start": 1.5},
            {"word": "$5", "start": 2.5},
        ],
    )
    peaks = write_json(
        tmp_path / "audio_peaks.json",
        [
            {"frame": 210, "peak": True, "bass": 0.71},
            {"frame": 240, "peak": False, "bass": 0.95},
            {"frame": 270, "peak": True, "bass": 0.72},
        ],
    )

    payload = spotter.spot_sfx_cues(
        words_path=words, peaks_path=peaks, duration_sec=6.0, fps=60
    )

    # Only emphasis words trigger, and only peaks at or above 0.72 bass.
    assert [(cue["time_sec"], cue["bucket"]) for cue in payload["cues"]] == [
        (1.5, "mechanical_ui_tick"),
        (2.5, "mechanical_ui_tick"),
        (4.5, "sub_bass_riser"),
    ]
    assert payload["cues"][-1]["reason"] == "audio_bass_impact"


def test_zero_repeat_within_one_video(tmp_path, monkeypatch):
    stub_pools(
        monkeypatch,
        make_pools(
            shutter_whip=[Path("/vault/whoosh_a.wav"), Path("/vault/whoosh_b.wav")],
            paper_flip_tear=[Path("/vault/paper_a.wav")],
            mechanical_ui_tick=[Path("/vault/click_a.wav")],
            sub_bass_riser=[Path("/vault/boom_a.wav")],
        ),
    )
    storyboard = write_json(
        tmp_path / "storyboard.json",
        {
            "scenes": [
                {"startTime": float(i + 1), "title": "camera whip"} for i in range(8)
            ]
        },
    )

    payload = spotter.spot_sfx_cues(storyboard_path=storyboard, duration_sec=10.0)

    paths = [cue["path"] for cue in payload["cues"]]
    # Five files exist, so eight beats produce five cues and no repeats,
    # even though later beats fall back to other buckets.
    assert payload["total_cues"] == 5
    assert len(set(paths)) == len(paths)
    assert [cue["bucket"] for cue in payload["cues"]] == [
        "shutter_whip",
        "shutter_whip",
        "paper_flip_tear",
        "mechanical_ui_tick",
        "sub_bass_riser",
    ]
    assert payload["gate_0_8_zero_repeat_enforced"] is True

    # The no-repeat rule is per video: a fresh call may reuse the same file.
    again = spotter.spot_sfx_cues(storyboard_path=storyboard, duration_sec=10.0)
    assert again["cues"][0]["path"] == paths[0]


def test_zero_repeat_treats_same_path_in_two_buckets_as_used(tmp_path, monkeypatch):
    stub_pools(
        monkeypatch,
        make_pools(
            shutter_whip=[Path("/vault/Whoosh.wav")],
            paper_flip_tear=[Path("/vault/whoosh.wav")],
        ),
    )
    storyboard = write_json(
        tmp_path / "storyboard.json",
        {
            "scenes": [
                {"startTime": 1.0, "title": "camera whip"},
                {"startTime": 2.0, "title": "paper headline"},
                {"startTime": 3.0, "title": "camera whip"},
            ]
        },
    )

    payload = spotter.spot_sfx_cues(storyboard_path=storyboard, duration_sec=5.0)

    assert payload["total_cues"] == 1
    assert payload["cues"][0]["path"] == "/vault/Whoosh.wav"


def test_empty_beat_input_falls_back_to_a_beat_grid(tmp_path, monkeypatch):
    stub_pools(
        monkeypatch,
        make_pools(
            shutter_whip=[Path("/vault/whoosh_a.wav"), Path("/vault/whoosh_b.wav")]
        ),
    )
    storyboard = write_json(tmp_path / "storyboard.json", {"scenes": []})
    words = write_json(tmp_path / "words.json", [])
    peaks = write_json(tmp_path / "audio_peaks.json", [])

    payload = spotter.spot_sfx_cues(
        storyboard_path=storyboard,
        words_path=words,
        peaks_path=peaks,
        duration_sec=3.0,
    )

    assert [cue["time_sec"] for cue in payload["cues"]] == [0.0, 1.25]
    assert [cue["bucket"] for cue in payload["cues"]] == ["shutter_whip"] * 2
    assert [cue["reason"] for cue in payload["cues"]] == ["beat_transition"] * 2
    paths = [cue["path"] for cue in payload["cues"]]
    assert len(set(paths)) == len(paths)


def test_empty_beat_input_with_empty_pools_has_no_cues(tmp_path, monkeypatch):
    stub_pools(monkeypatch, make_pools())
    storyboard = write_json(tmp_path / "storyboard.json", {"beats": []})

    payload = spotter.spot_sfx_cues(storyboard_path=storyboard, duration_sec=3.0)

    assert payload == {
        "version": "6.6",
        "gate_0_8_zero_repeat_enforced": True,
        "total_cues": 0,
        "buckets_available": {bucket: 0 for bucket in BUCKETS},
        "cues": [],
    }


def test_empty_beat_input_shorter_than_the_grid_has_no_cues(tmp_path, monkeypatch):
    stub_pools(
        monkeypatch, make_pools(shutter_whip=[Path("/vault/whoosh_a.wav")])
    )
    storyboard = write_json(tmp_path / "storyboard.json", {"scenes": []})

    payload = spotter.spot_sfx_cues(storyboard_path=storyboard, duration_sec=0.4)

    assert payload["total_cues"] == 0
    assert payload["cues"] == []


def test_close_and_late_beats_do_not_consume_files(tmp_path, monkeypatch):
    stub_pools(
        monkeypatch,
        make_pools(
            shutter_whip=[
                Path("/vault/whoosh_a.wav"),
                Path("/vault/whoosh_b.wav"),
                Path("/vault/whoosh_c.wav"),
            ]
        ),
    )
    storyboard = write_json(
        tmp_path / "storyboard.json",
        {
            "scenes": [
                {"startTime": 1.0, "title": "camera whip"},
                # Inside the 0.55s minimum spacing, so this beat is skipped.
                {"startTime": 1.2, "title": "camera whip"},
                {"startTime": 2.0, "title": "camera whip"},
                # Past duration - 0.15s, so this beat is skipped too.
                {"startTime": 3.0, "title": "camera whip"},
            ]
        },
    )

    payload = spotter.spot_sfx_cues(storyboard_path=storyboard, duration_sec=3.0)

    assert [cue["time_sec"] for cue in payload["cues"]] == [0.96, 1.96]
    assert [Path(cue["path"]).name for cue in payload["cues"]] == [
        "whoosh_a.wav",
        "whoosh_b.wav",
    ]
