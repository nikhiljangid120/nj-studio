"""Unit tests for the auto storyboarder, without the real asset catalog.

``MASTER_CATALOG_PATH`` is pointed at a missing file by default (and at
synthetic catalogs where a test needs plates), so the results never depend
on ``assets/master_asset_catalog.json`` and no media files are needed.
"""

import importlib.util
import json
import sys
from pathlib import Path

import pytest


MODULE_PATH = (
    Path(__file__).resolve().parents[1] / "engine" / "director" / "auto_storyboard.py"
)
spec = importlib.util.spec_from_file_location("auto_storyboard", MODULE_PATH)
assert spec is not None and spec.loader is not None
storyboarder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(storyboarder)

DEFAULT_PLATE = "plates/director_apple_silk_cobalt_16x9.png"


@pytest.fixture(autouse=True)
def missing_catalog(tmp_path, monkeypatch):
    """Keep tests offline/deterministic: no catalog unless a test writes one."""
    monkeypatch.setattr(
        storyboarder, "MASTER_CATALOG_PATH", tmp_path / "missing_catalog.json"
    )


def write_json(path, payload):
    path.write_text(json.dumps(payload), encoding="utf-8")
    return path


def write_catalog(tmp_path, monkeypatch, payload):
    catalog = write_json(tmp_path / "catalog.json", payload)
    monkeypatch.setattr(storyboarder, "MASTER_CATALOG_PATH", catalog)
    return catalog


def run_cli(monkeypatch, capsys, *args):
    monkeypatch.setattr(sys, "argv", ["auto_storyboard", *args])
    storyboarder.main()
    return capsys.readouterr()


# ---------------------------------------------------------------------------
# build_storyboard: happy path
# ---------------------------------------------------------------------------


def test_build_storyboard_assigns_scenes_and_foley():
    beats = [
        {"start": 0.0, "end": 2.0, "text": "Hook"},
        {"start": 2.0, "end": 5.5, "text": "Payoff"},
    ]

    board = storyboarder.build_storyboard(beats, "director_launch", fps=60)

    assert board["version"] == "OS v10.2"
    assert board["channel"] == "director_launch"
    assert board["fps"] == 60
    assert board["scenes"] == [
        {
            "index": 0,
            "startFrame": 0,
            "durationInFrames": 120,
            "text": "Hook",
            "cameraPreset": "hero_portal_pullout",
            "viralPrimitive": "BentoGridExpandShowcase",
            "plate": DEFAULT_PLATE,
            "sfxEvent": "cursor_click",
        },
        {
            "index": 1,
            "startFrame": 120,
            "durationInFrames": 210,
            "text": "Payoff",
            "cameraPreset": "macro_dutch_left",
            "viralPrimitive": "ElasticPushTypography",
            "plate": DEFAULT_PLATE,
            "sfxEvent": "ios_pop",
        },
    ]
    # One foley event per scene, timed at the beat start, same SFX as scene.
    assert board["foleyEvents"] == [
        {"time": 0.0, "event": "cursor_click"},
        {"time": 2.0, "event": "ios_pop"},
    ]


@pytest.mark.parametrize(
    ("channel", "camera", "hook", "sfx"),
    [
        ("director_launch", "hero_portal_pullout", "BentoGridExpandShowcase", "cursor_click"),
        ("faceless_story", "hero_portal_pullout", "MatchCutHeadlineFlash", "match_cut_shutter"),
        ("rulebreak_sim", "low_angle_power_push", "IrisRingTunnelTransition", "portal_whoosh"),
        ("zeroday_lore", "overhead_topdown_drift", "MatchCutHeadlineFlash", "match_cut_shutter"),
        ("list_loot", "impact_slam_shake", "LoadingCounterHook", "checkbox_tick"),
        ("ugc_demo", "overhead_topdown_drift", "ElasticPushTypography", "ios_pop"),
    ],
)
def test_every_channel_opens_with_its_first_preset_hook_and_sfx(channel, camera, hook, sfx):
    board = storyboarder.build_storyboard([{"text": "open"}], channel)

    (scene,) = board["scenes"]
    assert scene["cameraPreset"] == camera
    assert scene["viralPrimitive"] == hook
    assert scene["sfxEvent"] == sfx
    assert board["foleyEvents"] == [{"time": 0.0, "event": sfx}]


@pytest.mark.parametrize("channel", sorted(storyboarder.CHANNEL_PRESETS))
def test_cameras_and_hooks_cycle_without_adjacent_repeats(channel):
    cam_pool = storyboarder.CHANNEL_PRESETS[channel]
    hook_pool = storyboarder.VIRAL_HOOKS_BY_CHANNEL[channel]
    beats = [{"text": f"beat {i}"} for i in range(20)]

    board = storyboarder.build_storyboard(beats, channel)

    cameras = [scene["cameraPreset"] for scene in board["scenes"]]
    hooks = [scene["viralPrimitive"] for scene in board["scenes"]]
    assert cameras == [cam_pool[i % len(cam_pool)] for i in range(20)]
    assert hooks == [hook_pool[i % len(hook_pool)] for i in range(20)]
    assert all(a != b for a, b in zip(cameras, cameras[1:]))
    # Every assigned hook maps to its catalogued SFX event.
    assert [scene["sfxEvent"] for scene in board["scenes"]] == [
        storyboarder.SFX_BY_HOOK[hook] for hook in hooks
    ]
    assert [scene["index"] for scene in board["scenes"]] == list(range(20))


def test_repeated_camera_in_pool_is_skipped_for_next_preset(monkeypatch):
    # The shipped pools have no adjacent duplicates, so exercise the
    # anti-repeat guard with a synthetic pool that does.
    monkeypatch.setitem(storyboarder.CHANNEL_PRESETS, "test_channel", ["cam_a", "cam_a", "cam_b"])
    monkeypatch.setitem(storyboarder.VIRAL_HOOKS_BY_CHANNEL, "test_channel", ["UnknownHook"])

    board = storyboarder.build_storyboard([{}, {}, {}], "test_channel")

    assert [scene["cameraPreset"] for scene in board["scenes"]] == ["cam_a", "cam_b", "cam_a"]
    # A hook with no SFX mapping falls back to the default pop.
    assert [scene["sfxEvent"] for scene in board["scenes"]] == ["ios_pop"] * 3


def test_missing_beat_fields_default_to_grid_timing_and_empty_text():
    board = storyboarder.build_storyboard([{}, {"start": 10.0}, {"end": 9.0}], "ugc_demo", fps=30)

    scenes = board["scenes"]
    # Beat 0: starts at 0, lasts the default 2.5s. Beat 1: explicit start,
    # default 2.5s duration. Beat 2: grid start (2 * 2.5s), explicit end.
    assert [(s["startFrame"], s["durationInFrames"]) for s in scenes] == [
        (0, 75),
        (300, 75),
        (150, 120),
    ]
    assert [s["text"] for s in scenes] == ["", "", ""]
    assert [event["time"] for event in board["foleyEvents"]] == [0.0, 10.0, 5.0]


def test_frame_math_scales_with_fps_and_rounds_foley_time():
    beats = [{"start": 1.23456, "end": 3.73456, "text": "timed"}]

    board = storyboarder.build_storyboard(beats, "list_loot", fps=24)

    (scene,) = board["scenes"]
    assert scene["startFrame"] == round(1.23456 * 24)
    assert scene["durationInFrames"] == 60  # exactly 2.5s at 24fps
    assert board["foleyEvents"] == [{"time": 1.235, "event": "checkbox_tick"}]


def test_numeric_string_timestamps_are_accepted():
    board = storyboarder.build_storyboard(
        [{"start": "1.5", "end": "4.0", "text": "strings"}], "zeroday_lore", fps=60
    )

    (scene,) = board["scenes"]
    assert scene["startFrame"] == 90
    assert scene["durationInFrames"] == 150


# ---------------------------------------------------------------------------
# build_storyboard: catalog / plates
# ---------------------------------------------------------------------------


def test_catalog_plates_cycle_in_order(tmp_path, monkeypatch):
    write_catalog(
        tmp_path,
        monkeypatch,
        {"plates_manifest": [{"file": "plates/a.png"}, {"file": "plates/b.png"}]},
    )

    board = storyboarder.build_storyboard([{}, {}, {}], "faceless_story")

    assert [scene["plate"] for scene in board["scenes"]] == [
        "plates/a.png",
        "plates/b.png",
        "plates/a.png",
    ]


@pytest.mark.parametrize(
    "catalog",
    [
        {},
        {"plates_manifest": []},
        {"unrelated_key": [{"file": "plates/ignored.png"}]},
    ],
)
def test_catalog_without_plates_uses_default_plate(tmp_path, monkeypatch, catalog):
    write_catalog(tmp_path, monkeypatch, catalog)

    board = storyboarder.build_storyboard([{}], "faceless_story")

    assert board["scenes"][0]["plate"] == DEFAULT_PLATE


def test_malformed_catalog_json_raises(tmp_path, monkeypatch):
    catalog = tmp_path / "catalog.json"
    catalog.write_text("{not json", encoding="utf-8")
    monkeypatch.setattr(storyboarder, "MASTER_CATALOG_PATH", catalog)

    with pytest.raises(json.JSONDecodeError):
        storyboarder.build_storyboard([{}], "faceless_story")


def test_catalog_plate_without_file_key_raises(tmp_path, monkeypatch):
    write_catalog(tmp_path, monkeypatch, {"plates_manifest": [{"name": "a.png"}]})

    with pytest.raises(KeyError, match="file"):
        storyboarder.build_storyboard([{}], "faceless_story")


# ---------------------------------------------------------------------------
# build_storyboard: empty / invalid inputs
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("channel", sorted(storyboarder.CHANNEL_PRESETS))
def test_empty_beats_produce_empty_storyboard(channel):
    board = storyboarder.build_storyboard([], channel, fps=30)

    assert board == {
        "version": "OS v10.2",
        "channel": channel,
        "fps": 30,
        "scenes": [],
        "foleyEvents": [],
    }


@pytest.mark.parametrize("channel", ["", "unknown_channel", "Director_Launch", "director"])
def test_unsupported_channel_raises_value_error(channel):
    with pytest.raises(ValueError, match="Unsupported channel profile"):
        storyboarder.build_storyboard([{}], channel)


def test_zero_and_negative_durations_clamp_to_one_frame():
    beats = [
        {"start": 2.0, "end": 2.0, "text": "instant"},
        {"start": 5.0, "end": 4.0, "text": "backwards"},
    ]

    board = storyboarder.build_storyboard(beats, "rulebreak_sim", fps=60)

    assert [scene["durationInFrames"] for scene in board["scenes"]] == [1, 1]
    assert [scene["startFrame"] for scene in board["scenes"]] == [120, 300]


@pytest.mark.parametrize(
    ("beat", "error"),
    [
        ({"start": "soon"}, ValueError),
        ({"end": "later"}, ValueError),
        ({"start": None}, TypeError),
        ({"end": None}, TypeError),
    ],
)
def test_non_numeric_timestamps_raise(beat, error):
    with pytest.raises(error):
        storyboarder.build_storyboard([beat], "director_launch")


def test_non_dict_beat_raises():
    with pytest.raises(AttributeError):
        storyboarder.build_storyboard(["not a beat"], "director_launch")


def test_none_beats_raise():
    with pytest.raises(TypeError):
        storyboarder.build_storyboard(None, "director_launch")


# ---------------------------------------------------------------------------
# CLI (main)
# ---------------------------------------------------------------------------


def test_cli_accepts_beat_list_and_creates_output_directories(tmp_path, monkeypatch, capsys):
    source = write_json(
        tmp_path / "beats.json",
        [{"start": 0, "end": 2, "text": "Hook"}, {"start": 2, "end": 4, "text": "Body"}],
    )
    output = tmp_path / "nested" / "dir" / "storyboard.json"

    result = run_cli(
        monkeypatch, capsys,
        "--input", str(source), "--out", str(output),
        "--channel", "ugc_demo", "--fps", "30",
    )

    assert "Generated 2 scenes" in result.out
    assert str(output) in result.out
    board = json.loads(output.read_text(encoding="utf-8"))
    assert board["channel"] == "ugc_demo"
    assert board["fps"] == 30
    assert [scene["text"] for scene in board["scenes"]] == ["Hook", "Body"]
    assert [scene["durationInFrames"] for scene in board["scenes"]] == [60, 60]


def test_cli_accepts_beats_object_with_defaults(tmp_path, monkeypatch, capsys):
    source = write_json(tmp_path / "script.json", {"beats": [{"text": "Only beat"}]})
    output = tmp_path / "storyboard.json"

    result = run_cli(monkeypatch, capsys, "--input", str(source), "--out", str(output))

    assert "Generated 1 scenes" in result.out
    board = json.loads(output.read_text(encoding="utf-8"))
    # Defaults: director_launch at 60fps, grid timing for the lone beat.
    assert board["channel"] == "director_launch"
    assert board["fps"] == 60
    assert board["scenes"][0]["cameraPreset"] == "hero_portal_pullout"
    assert board["scenes"][0]["durationInFrames"] == 150


@pytest.mark.parametrize("payload", [[], {}, {"beats": []}])
def test_cli_empty_input_writes_empty_storyboard(tmp_path, monkeypatch, capsys, payload):
    source = write_json(tmp_path / "empty.json", payload)
    output = tmp_path / "storyboard.json"

    result = run_cli(monkeypatch, capsys, "--input", str(source), "--out", str(output))

    assert "Generated 0 scenes" in result.out
    board = json.loads(output.read_text(encoding="utf-8"))
    assert board["scenes"] == []
    assert board["foleyEvents"] == []


def test_cli_missing_input_file_raises(tmp_path, monkeypatch, capsys):
    with pytest.raises(FileNotFoundError):
        run_cli(
            monkeypatch, capsys,
            "--input", str(tmp_path / "nope.json"),
            "--out", str(tmp_path / "storyboard.json"),
        )
    assert not (tmp_path / "storyboard.json").exists()


def test_cli_invalid_json_input_raises(tmp_path, monkeypatch, capsys):
    source = tmp_path / "broken.json"
    source.write_text("[{", encoding="utf-8")

    with pytest.raises(json.JSONDecodeError):
        run_cli(
            monkeypatch, capsys,
            "--input", str(source), "--out", str(tmp_path / "storyboard.json"),
        )


@pytest.mark.parametrize(
    "args",
    [
        [],  # --input and --out are required
        ["--input", "in.json"],  # --out missing
        ["--input", "in.json", "--out", "out.json", "--channel", "nope"],
        ["--input", "in.json", "--out", "out.json", "--fps", "sixty"],
    ],
)
def test_cli_invalid_arguments_exit_with_code_2(monkeypatch, capsys, args):
    monkeypatch.setattr(sys, "argv", ["auto_storyboard", *args])

    with pytest.raises(SystemExit) as exc:
        storyboarder.main()

    assert exc.value.code == 2
    assert capsys.readouterr().err  # argparse explains the problem on stderr
