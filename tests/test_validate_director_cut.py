"""Unit tests for the director cut pre-flight validator."""

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pytest


MODULE_PATH = Path(__file__).resolve().parents[1] / "engine" / "qa" / "validate_director_cut.py"
spec = importlib.util.spec_from_file_location("validate_director_cut", MODULE_PATH)
assert spec is not None and spec.loader is not None
validator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(validator)


def shot(sid, start, end):
    return {
        "shot_id": sid, "start_s": start, "end_s": end, "duration_s": end - start,
        "shot_type": "medium_action", "camera_motion": {"scale_delta": 0.06},
        "speed_curve": {"active": False}, "hero_text": {"text": "GO", "in_s": 0.05},
        "sfx_cues": [{"offset_from_cut_s": -0.1}], "pre_drop_vacuum_s": 0.12,
    }


def valid_cut():
    """A new minimal cut that the validator accepts."""
    return {
        "project_meta": {"total_duration_s": 5.6, "engine": "remotion"},
        "global_grade": {}, "pacing_arc": {},
        "shots": [shot("S1", 0, 1.4), shot("S2", 1.4, 3.2), shot("S3", 3.2, 5.6)],
    }


def codes(cut, words=None):
    return validator.validate_director_cut(cut, words)[1]


def test_minimal_valid_cut_passes():
    assert validator.validate_director_cut(valid_cut()) == (True, [])


@pytest.mark.parametrize("key", ["project_meta", "global_grade", "pacing_arc", "shots"])
def test_missing_top_level_key(key):
    cut = valid_cut()
    del cut[key]
    assert ("SCHEMA_MISSING_KEY", f"Missing required top-level key: '{key}'") in codes(cut)


def test_empty_shots():
    cut = valid_cut()
    cut["shots"] = []
    assert codes(cut) == [("SCHEMA_EMPTY_SHOTS", "'shots' must be a non-empty list.")]


@pytest.mark.parametrize("mutation, needle", [
    (lambda c: c["shots"][0].update(duration_s=1.6), "shots[0] duration_s"),
    (lambda c: c["shots"][0].update(hero_text=None), "shots[0].hero_text"),
    (lambda c: c["shots"][0]["hero_text"].update(in_s=0.2), "shots[0].hero_text.in_s"),
    (lambda c: c["shots"][1].update(start_s=3.0), "Only 1 shot(s) start before 3.0s"),
])
def test_scroll_stop_hook_cases(mutation, needle):
    cut = valid_cut()
    mutation(cut)
    assert any(code == "WEAK_SCROLL_STOP_HOOK" and needle in message for code, message in codes(cut))


@pytest.mark.parametrize("mutate, code, key", [
    (lambda c: c["shots"][0].update(duration_s=2.3, camera_motion={}, speed_curve={}), "STATIC_SHOT_VIOLATION", "S1"),
    (lambda c: c["shots"][0]["hero_text"].update(text="one two three four five"), "TEXT_CLUTTER_VIOLATION", "S1"),
    (lambda c: c["shots"][0]["hero_text"].update(text="A — B"), "EM_DASH_VIOLATION", "S1"),
    (lambda c: c["shots"][0]["hero_text"].update(y_px=100), "SAFE_ZONE_VIOLATION", "S1"),
    (lambda c: [s.update(pre_drop_vacuum_s=0) for s in c["shots"]], "MISSING_CONTRAST_CLIMAX", "pre_drop_vacuum_s"),
    (lambda c: [s.update(sfx_cues=[]) for s in c["shots"]], "FLAT_SOUND_DESIGN", "offset_from_cut_s"),
    (lambda c: c["shots"][0].update(beat="01 // stat_card"), "WIDGET_SLOP_VIOLATION", "shots[0].beat"),
    (lambda c: c["shots"][0].update(beat="EditorialTopBar"), "HEADER_CHROME_VIOLATION", "shots[0].beat"),
    (lambda c: c["project_meta"].update(style_pack="explainer"), "MISSING_POLARITY_FLIP", "polarity_flip"),
])
def test_other_emitted_error_codes(mutate, code, key):
    cut = valid_cut()
    mutate(cut)
    assert any(found == code and key in message for found, message in codes(cut))


def test_rigid_layout_violation():
    cut = valid_cut()
    for item in cut["shots"]:
        item["layout_mode"] = "split_stage"
    cut["shots"][2]["duration_s"] = 10
    assert any(code == "RIGID_LAYOUT_VIOLATION" and "split_stage" in msg for code, msg in codes(cut))


def test_flat_stretch_violation():
    cut = valid_cut()
    for item in cut["shots"]:
        item["camera_motion"] = {}
    assert any(code == "FLAT_STRETCH_VIOLATION" and "flat_stretch_pct" in msg for code, msg in codes(cut))


def test_audio_drift_violation():
    cut = valid_cut()
    assert any(code == "AUDIO_DRIFT_VIOLATION" and "max_end_s" in msg for code, msg in codes(cut, [{"end": 7}]))


@pytest.mark.parametrize("contents, expected", [(valid_cut(), 0), ({"shots": []}, 2)])
def test_cli_file_exit_codes(tmp_path, contents, expected):
    path = tmp_path / "cut.json"
    path.write_text(json.dumps(contents), encoding="utf-8")
    result = subprocess.run([sys.executable, str(MODULE_PATH), str(path)], capture_output=True, text=True)
    assert result.returncode == expected


def test_cli_self_test_exit_code():
    result = subprocess.run([sys.executable, str(MODULE_PATH), "--self-test"], capture_output=True, text=True)
    assert result.returncode == 0
