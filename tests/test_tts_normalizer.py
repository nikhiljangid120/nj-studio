"""Unit coverage for the text-only normalizer, without importing a TTS engine."""

import importlib.util
from pathlib import Path

import pytest


MODULE_PATH = Path(__file__).resolve().parents[1] / "engine" / "audio" / "tts_normalizer.py"
spec = importlib.util.spec_from_file_location("tts_normalizer", MODULE_PATH)
assert spec is not None and spec.loader is not None
normalizer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(normalizer)


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("$3.79B", "3.79 billion dollars"),
        ("$120M", "120 million dollars"),
        ("$12.5 million", "12.5 million dollars"),
        ("$50K", "50 thousand dollars"),
        ("$0.75", "0.75 dollars"),
        ("$500", "500 dollars"),
        ("Budget: $2B, $50k.", "Budget: 2 billion dollars, 50 thousand dollars."),
    ],
)
def test_normalize_currency(source, expected):
    assert normalizer.normalize_currency(source) == expected


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("212GB", "212 gigabytes"),
        ("1.5 tb", "1.5 terabytes"),
        ("500MB", "500 megabytes"),
        ("132M hours", "132 million hours"),
        ("2.5M users", "2.5 million users"),
        ("132M", "132 million"),
        ("GB, X212GB and 212GBps", "GB, X212GB and 212GBps"),
    ],
)
def test_normalize_units_and_quantities(source, expected):
    assert normalizer.normalize_units_and_quantities(source) == expected


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("NASA", "Nah-sah"),
        ("NATO", "Nay-toe"),
        ("FBI, CIA!", "F B I, C I A!"),
        ("SAM.gov", "Sam dot gov"),
        ("ICE and ImmigrationOS", "Ice and Immigration O S"),
        ("nasa and fbi", "nasa and fbi"),
        ("NASA2 XNASA FBI1", "NASA2 XNASA FBI1"),
        ("", ""),
    ],
)
def test_normalize_acronyms_for_tts(source, expected):
    assert normalizer.normalize_acronyms_for_tts(source) == expected


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("Three \u2014 99 points", "Three... 99 points"),
        ("Five \u2013 first result", "Five... first result"),
        ("And one - last result", "And one... last result"),
        ("Rank #2: runner up", "Rank #2... runner up"),
        ("One already normalized", "One already normalized"),
    ],
)
def test_normalize_countdown_ranks(source, expected):
    assert normalizer.normalize_countdown_ranks(source) == expected


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("", ""),
        ("  \t\n  ", ""),
        ("  10 gigabytes, 5 dollars.  ", "10 gigabytes, 5 dollars."),
        ("Rank #2: NASA spent $1.5M; 500MB....",
         "Rank #2... Nah-sah spent 1.5 million dollars, 500 megabytes..."),
        ("A quiet start \u2014 a quick finish \u2013 then rest",
         "A quiet start, a quick finish, then rest"),
    ],
)
def test_normalize_for_tts(source, expected):
    assert normalizer.normalize_for_tts(source) == expected


def test_percentage_does_not_lose_its_value():
    # The current normalizer has no dedicated percentage expansion.
    # This test checks preservation, not spoken percentage formatting.
    assert normalizer.normalize_for_tts("15% of 2GB") == "15% of 2 gigabytes"


def test_normalize_cta_polls():
    assert normalizer.normalize_cta_polls("Comment A or B") == "Comment, letter A, or letter B,"
    assert (
        normalizer.normalize_cta_polls("Comment 'A' for yes, or 'B' for no.")
        == "Comment, letter A, for yes, or letter B, for no."
    )


def test_strip_em_dashes():
    assert normalizer.strip_em_dashes("Hello \u2014 world \u2013 today") == "Hello, world, today"


def test_detect_and_assert_slop_phrases():
    assert normalizer.detect_slop_phrases("In this video, we look at data.") == ["In this video"]
    assert any("EM_DASH_VIOLATION" in h for h in normalizer.detect_slop_phrases("Wait \u2014 what?"))
    with pytest.raises(ValueError, match="A6 AI-Slop Guard"):
        normalizer.assert_no_slop_phrases("Without further ado, let's dive in.")
    normalizer.assert_no_slop_phrases("Clean factual narration.")


def test_normalize_micro_pauses():
    assert normalizer.normalize_micro_pauses("First ; second : third....") == "First, second... third..."
    assert normalizer.normalize_micro_pauses("") == ""


def test_get_sentence_cadence():
    assert normalizer.get_sentence_cadence("What happened?", is_punchline=True) == {"speed": 0.96, "pause_s": 0.26}
    assert normalizer.get_sentence_cadence("Setup line.", is_punchline=False) == {"speed": 1.04, "pause_s": 0.22}
    assert normalizer.get_sentence_cadence("Trailing", is_punchline=False) == {"speed": 1.04, "pause_s": 0.18}


def test_chunk_text_for_tts_respects_max_chars():
    text = " ".join(f"Sentence number {i} is short and clear." for i in range(25))
    chunks = normalizer.chunk_text_for_tts(text, max_chars=120)
    assert len(chunks) > 1
    assert all(len(c) <= 120 for c in chunks)
