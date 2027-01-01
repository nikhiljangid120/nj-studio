"""Unit coverage for the UGC brief validator / 4-hook variant builder.

The builder is stdlib-only, so it is loaded by path (matching
tests/test_caption_aligner.py) and exercised with synthetic briefs and
``tmp_path`` JSON files. No network or rendering is required.
"""

import importlib.util
import json
import sys
from pathlib import Path

import pytest


MODULE_PATH = (
    Path(__file__).resolve().parents[1]
    / "engine"
    / "director"
    / "ugc_brief_builder.py"
)
spec = importlib.util.spec_from_file_location("ugc_brief_builder", MODULE_PATH)
assert spec is not None and spec.loader is not None
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)

VARIANT_KEYS = ["problem_first", "demo_first", "detail_first", "question_first"]
DEFAULT_HOOKS = {
    "problem_first": "Still doing this workflow manually every day?",
    "demo_first": "Watch how this handles the entire workflow in 10 seconds.",
    "detail_first": "Look closely at this one output detail.",
    "question_first": "How do you ship this without burning hours?",
}


def script_of(word_count):
    """A neutral script of exactly ``word_count`` words (no banned terms)."""
    return " ".join(f"word{i}" for i in range(word_count))


def valid_brief(**overrides):
    brief = {
        "script": script_of(50),
        "realScreenRecordingOrCutawayClips": ["clips/screen_recording.mp4"],
    }
    brief.update(overrides)
    return brief


def run_cli(monkeypatch, capsys, *args):
    monkeypatch.setattr(sys, "argv", ["ugc_brief_builder", *args])
    builder.main()
    return capsys.readouterr()


# ---------------------------------------------------------------------------
# validate_ugc_brief: happy path and word-count boundaries
# ---------------------------------------------------------------------------


def test_valid_brief_has_no_warnings():
    assert builder.validate_ugc_brief(valid_brief()) == []


@pytest.mark.parametrize("word_count", [45, 50, 65])
def test_word_count_inside_target_range(word_count):
    brief = valid_brief(script=script_of(word_count))
    assert builder.validate_ugc_brief(brief) == []


@pytest.mark.parametrize("word_count", [0, 1, 44, 66, 120])
def test_word_count_outside_target_range_warns(word_count):
    brief = valid_brief(script=script_of(word_count))
    assert builder.validate_ugc_brief(brief) == [
        f"Script word count is {word_count} "
        "(target: 45 to 65 words for 20-30s)."
    ]


@pytest.mark.parametrize("brief", [{}, {"script": ""}, {"script": "   \n\t "}])
def test_missing_or_empty_script_warns(brief):
    warnings = builder.validate_ugc_brief(brief)
    assert warnings[0].startswith("Script word count is 0 ")


def test_extra_whitespace_does_not_change_word_count():
    script = "  " + " \n ".join(script_of(45).split()) + "  "
    assert builder.validate_ugc_brief(valid_brief(script=script)) == []


@pytest.mark.parametrize(
    ("script", "counted_words"),
    [(None, 1), (12345, 1)],  # non-string scripts are coerced with str()
)
def test_non_string_script_is_coerced(script, counted_words):
    warnings = builder.validate_ugc_brief(valid_brief(script=script))
    assert warnings == [
        f"Script word count is {counted_words} "
        "(target: 45 to 65 words for 20-30s)."
    ]


# ---------------------------------------------------------------------------
# validate_ugc_brief: banned hype phrases
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("term", builder.BANNED_HYPE)
def test_each_banned_hype_phrase_warns(term):
    brief = valid_brief(script=f"{script_of(49)} {term}")
    # Some phrases are two words; keep the total inside 45-65 either way.
    warnings = builder.validate_ugc_brief(brief)
    assert warnings == [f"Banned hype/prompt phrase detected: '{term}'."]


def test_banned_hype_check_is_case_insensitive():
    brief = valid_brief(script=f"{script_of(48)} STUNNING Cinematic")
    assert builder.validate_ugc_brief(brief) == [
        "Banned hype/prompt phrase detected: 'stunning'.",
        "Banned hype/prompt phrase detected: 'cinematic'.",
    ]


def test_multiple_banned_phrases_reported_in_banned_list_order():
    # Warnings follow BANNED_HYPE order, not order of appearance.
    brief = valid_brief(script=f"{script_of(46)} cinematic stunning revolutionary")
    assert builder.validate_ugc_brief(brief) == [
        "Banned hype/prompt phrase detected: 'revolutionary'.",
        "Banned hype/prompt phrase detected: 'stunning'.",
        "Banned hype/prompt phrase detected: 'cinematic'.",
    ]


def test_repeated_banned_phrase_warns_once():
    brief = valid_brief(script=f"{script_of(47)} stunning stunning stunning")
    assert builder.validate_ugc_brief(brief) == [
        "Banned hype/prompt phrase detected: 'stunning'."
    ]


# ---------------------------------------------------------------------------
# validate_ugc_brief: unverified personal-use claims
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "claim",
    [
        "i used this for the demo",
        "I USED THIS FOR work",
        "for 3 days straight",
        "for 2 weeks straight",
        "for 6 months straight",
        "it changed my life completely",
        "results are guaranteed today",
    ],
)
def test_unverified_claim_phrases_warn(claim):
    brief = valid_brief(script=f"{script_of(45)} {claim}")
    warnings = builder.validate_ugc_brief(brief)
    assert len(warnings) == 1
    assert warnings[0].startswith("Potential unverified personal-use claim")
    assert warnings[0].endswith("Use demo phrasing instead.")


@pytest.mark.parametrize(
    "near_miss",
    [
        "i used this in the demo",  # no "for"
        "for three days straight",  # spelled-out number
        "for 3 day straight",  # singular unit
        "it changed my workflow",  # not "my life"
        "results are not guaranteedx",  # word boundary required
    ],
)
def test_claim_near_misses_do_not_warn(near_miss):
    brief = valid_brief(script=f"{script_of(45)} {near_miss}")
    assert builder.validate_ugc_brief(brief) == []


# ---------------------------------------------------------------------------
# validate_ugc_brief: Real Footage Rule and combined warnings
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "clips", [None, "", [], False, 0], ids=["none", "empty-str", "empty", "false", "zero"]
)
def test_missing_or_empty_real_footage_clips_warn(clips):
    warnings = builder.validate_ugc_brief(valid_brief(
        realScreenRecordingOrCutawayClips=clips
    ))
    assert warnings == [
        "Missing realScreenRecordingOrCutawayClips (Real Footage Rule)."
    ]


def test_missing_real_footage_key_warns():
    brief = valid_brief()
    del brief["realScreenRecordingOrCutawayClips"]
    assert builder.validate_ugc_brief(brief) == [
        "Missing realScreenRecordingOrCutawayClips (Real Footage Rule)."
    ]


def test_combined_warnings_are_reported_together_in_order():
    brief = {"script": "This stunning tool is guaranteed"}
    warnings = builder.validate_ugc_brief(brief)
    assert warnings[0].startswith("Script word count is 5 ")
    assert warnings[1] == "Banned hype/prompt phrase detected: 'stunning'."
    assert "unverified personal-use claim" in warnings[2]
    assert warnings[3].startswith("Missing realScreenRecordingOrCutawayClips")
    assert len(warnings) == 4


def test_validate_does_not_mutate_brief():
    brief = valid_brief()
    snapshot = json.loads(json.dumps(brief))
    builder.validate_ugc_brief(brief)
    assert brief == snapshot


# ---------------------------------------------------------------------------
# build_four_hook_variants: defaults and overrides
# ---------------------------------------------------------------------------


def test_empty_brief_builds_four_default_variants():
    variants = builder.build_four_hook_variants({})
    assert list(variants) == VARIANT_KEYS
    for key in VARIANT_KEYS:
        assert variants[key] == {
            "hookVariant": key,
            "hookText": DEFAULT_HOOKS[key],
            "presenterClips": ["plates/saas_light_studio_desk_16x9.png"],
            "realScreenRecordingOrCutawayClips": [
                "plates/director_iphone_walnut_desk_16x9.png"
            ],
            "spokenCaptions": [],
            "aiDisclosureLabel": "AI Presenter Demo",
            "ctaText": "Try it free today",
        }


def test_hooks_dict_overrides_every_variant():
    hooks = {key: f"Custom {key} hook" for key in VARIANT_KEYS}
    variants = builder.build_four_hook_variants({"hooks": hooks})
    assert {k: v["hookText"] for k, v in variants.items()} == hooks


def test_partial_hooks_fall_back_per_variant():
    variants = builder.build_four_hook_variants(
        {"hooks": {"demo_first": "Only demo is custom"}}
    )
    assert variants["demo_first"]["hookText"] == "Only demo is custom"
    for key in ["problem_first", "detail_first", "question_first"]:
        assert variants[key]["hookText"] == DEFAULT_HOOKS[key]


def test_named_hook_fields_override_defaults():
    brief = {
        "problemHook": "Problem?",
        "demoHook": "Demo!",
        "detailHook": "Detail.",
        "questionHook": "Question?",
    }
    variants = builder.build_four_hook_variants(brief)
    assert [variants[k]["hookText"] for k in VARIANT_KEYS] == [
        "Problem?",
        "Demo!",
        "Detail.",
        "Question?",
    ]


def test_hooks_dict_takes_precedence_over_named_hook_fields():
    brief = {
        "problemHook": "From named field",
        "hooks": {"problem_first": "From hooks dict"},
    }
    variants = builder.build_four_hook_variants(brief)
    assert variants["problem_first"]["hookText"] == "From hooks dict"
    assert variants["demo_first"]["hookText"] == DEFAULT_HOOKS["demo_first"]


@pytest.mark.parametrize("hook_text", ["", None])
def test_explicit_empty_hook_text_is_kept_not_replaced(hook_text):
    # An explicitly provided (even empty) hook wins over the fallback.
    variants = builder.build_four_hook_variants(
        {"problemHook": "Named fallback", "hooks": {"problem_first": hook_text}}
    )
    assert variants["problem_first"]["hookText"] is hook_text


def test_shared_fields_propagate_to_all_variants():
    brief = {
        "presenterClips": ["plates/presenter.png"],
        "realScreenRecordingOrCutawayClips": ["clips/a.mp4", "clips/b.mp4"],
        "spokenCaptions": [{"text": "Hello", "start": 0.0}],
        "aiDisclosureLabel": "AI Demo",
        "ctaText": "Start now",
    }
    variants = builder.build_four_hook_variants(brief)
    for variant in variants.values():
        assert variant["presenterClips"] == ["plates/presenter.png"]
        assert variant["realScreenRecordingOrCutawayClips"] == [
            "clips/a.mp4",
            "clips/b.mp4",
        ]
        assert variant["spokenCaptions"] == [{"text": "Hello", "start": 0.0}]
        assert variant["aiDisclosureLabel"] == "AI Demo"
        assert variant["ctaText"] == "Start now"


def test_unknown_keys_are_ignored():
    brief = {"hooks": {"unknown_variant": "Nope"}, "extraField": 123}
    variants = builder.build_four_hook_variants(brief)
    assert list(variants) == VARIANT_KEYS
    assert all(v["hookText"] == DEFAULT_HOOKS[k] for k, v in variants.items())


@pytest.mark.parametrize("hooks", [None, [], "problem_first"])
def test_non_dict_hooks_raise_attribute_error(hooks):
    # Current behaviour: hooks must be a mapping; anything else crashes
    # rather than falling back to defaults (noted, not changed here).
    with pytest.raises(AttributeError):
        builder.build_four_hook_variants({"hooks": hooks})


# ---------------------------------------------------------------------------
# CLI (main): file output via tmp_path
# ---------------------------------------------------------------------------


def write_brief(tmp_path, brief):
    path = tmp_path / "brief.json"
    path.write_text(json.dumps(brief), encoding="utf-8")
    return path


def test_cli_writes_four_variant_files(tmp_path, monkeypatch, capsys):
    brief = valid_brief(hooks={"problem_first": "Custom problem hook"})
    brief_path = write_brief(tmp_path, brief)
    out_dir = tmp_path / "nested" / "variants"

    captured = run_cli(
        monkeypatch, capsys, "--brief", str(brief_path), "--out-dir", str(out_dir)
    )

    assert sorted(p.name for p in out_dir.iterdir()) == [
        f"ugc_{key}.json" for key in sorted(VARIANT_KEYS)
    ]
    for key in VARIANT_KEYS:
        payload = json.loads((out_dir / f"ugc_{key}.json").read_text("utf-8"))
        assert payload["hookVariant"] == key
    problem = json.loads((out_dir / "ugc_problem_first.json").read_text("utf-8"))
    assert problem["hookText"] == "Custom problem hook"
    assert problem["realScreenRecordingOrCutawayClips"] == [
        "clips/screen_recording.mp4"
    ]
    assert "WARNING" not in captured.out
    assert captured.out.count("[ugc_brief_builder] Wrote ") == 4


def test_cli_prints_warnings_but_still_writes_variants(
    tmp_path, monkeypatch, capsys
):
    brief_path = write_brief(tmp_path, {"script": "too short and stunning"})
    out_dir = tmp_path / "out"

    captured = run_cli(
        monkeypatch, capsys, "--brief", str(brief_path), "--out-dir", str(out_dir)
    )

    assert "[ugc_brief_builder] WARNING: Script word count is 4 " in captured.out
    assert "Banned hype/prompt phrase detected: 'stunning'." in captured.out
    assert "Missing realScreenRecordingOrCutawayClips" in captured.out
    assert len(list(out_dir.glob("ugc_*.json"))) == 4


def test_cli_overwrites_existing_variant_files(tmp_path, monkeypatch, capsys):
    brief_path = write_brief(tmp_path, valid_brief(ctaText="New CTA"))
    out_dir = tmp_path / "out"
    out_dir.mkdir()
    stale = out_dir / "ugc_problem_first.json"
    stale.write_text('{"stale": true}', encoding="utf-8")
    unrelated = out_dir / "keep.txt"
    unrelated.write_text("keep me", encoding="utf-8")

    run_cli(
        monkeypatch, capsys, "--brief", str(brief_path), "--out-dir", str(out_dir)
    )

    assert json.loads(stale.read_text("utf-8"))["ctaText"] == "New CTA"
    assert unrelated.read_text("utf-8") == "keep me"


def test_cli_missing_brief_file_raises_and_creates_nothing(
    tmp_path, monkeypatch
):
    out_dir = tmp_path / "out"
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "ugc_brief_builder",
            "--brief",
            str(tmp_path / "missing.json"),
            "--out-dir",
            str(out_dir),
        ],
    )
    with pytest.raises(FileNotFoundError):
        builder.main()
    assert not out_dir.exists()


@pytest.mark.parametrize("contents", ["{not json", "", "   "])
def test_cli_invalid_json_raises_and_creates_nothing(
    tmp_path, monkeypatch, contents
):
    brief_path = tmp_path / "brief.json"
    brief_path.write_text(contents, encoding="utf-8")
    out_dir = tmp_path / "out"
    monkeypatch.setattr(
        sys,
        "argv",
        ["ugc_brief_builder", "--brief", str(brief_path), "--out-dir", str(out_dir)],
    )
    with pytest.raises(json.JSONDecodeError):
        builder.main()
    assert not out_dir.exists()


@pytest.mark.parametrize("payload", [[], "just a string", 42, None])
def test_cli_non_object_json_brief_raises(tmp_path, monkeypatch, payload):
    # Current behaviour: the brief JSON must be an object; a list/string/
    # number/null crashes in validate_ugc_brief instead of a clean error.
    brief_path = write_brief(tmp_path, payload)
    out_dir = tmp_path / "out"
    monkeypatch.setattr(
        sys,
        "argv",
        ["ugc_brief_builder", "--brief", str(brief_path), "--out-dir", str(out_dir)],
    )
    with pytest.raises(AttributeError):
        builder.main()
    assert not out_dir.exists()


def test_cli_missing_required_args_exits_with_code_2(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["ugc_brief_builder"])
    with pytest.raises(SystemExit) as exc:
        builder.main()
    assert exc.value.code == 2
    assert "--brief" in capsys.readouterr().err
