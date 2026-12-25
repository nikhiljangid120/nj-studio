import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from engine.audio.tts_normalizer import (
    assert_no_slop_phrases,
    chunk_text_for_tts,
    detect_slop_phrases,
    get_sentence_cadence,
    normalize_acronyms_for_tts,
    normalize_countdown_ranks,
    normalize_cta_polls,
    normalize_currency,
    normalize_for_tts,
    normalize_micro_pauses,
    normalize_units_and_quantities,
    strip_em_dashes,
)


class TestNormalizeCurrency:
    def test_billions_millions_thousands_and_plain(self):
        assert normalize_currency("$3.79B") == "3.79 billion dollars"
        assert normalize_currency("$120M") == "120 million dollars"
        assert normalize_currency("$50K") == "50 thousand dollars"
        assert normalize_currency("$500") == "500 dollars"

    def test_spelled_out_units_and_case_insensitive(self):
        assert normalize_currency("$2.5 billion") == "2.5 billion dollars"
        assert normalize_currency("$32.5 million") == "32.5 million dollars"
        assert normalize_currency("$10k") == "10 thousand dollars"


class TestNormalizeUnitsAndQuantities:
    def test_data_storage_units(self):
        assert normalize_units_and_quantities("212GB") == "212 gigabytes"
        assert normalize_units_and_quantities("10TB") == "10 terabytes"
        assert normalize_units_and_quantities("500MB") == "500 megabytes"

    def test_millions_with_and_without_nouns(self):
        assert normalize_units_and_quantities("132M hours") == "132 million hours"
        assert normalize_units_and_quantities("132M") == "132 million"


class TestNormalizeAcronyms:
    def test_spoken_acronyms_and_spaced_initialisms(self):
        assert normalize_acronyms_for_tts("NASA and FBI investigated DHS.") == "Nah-sah and F B I investigated D H S."
        assert normalize_acronyms_for_tts("Check SAM.gov and ICE.") == "Check Sam dot gov and Ice."

    def test_does_not_mangle_substrings(self):
        assert normalize_acronyms_for_tts("POLICE and VOICE") == "POLICE and VOICE"

    def test_empty_string(self):
        assert normalize_acronyms_for_tts("") == ""


class TestNormalizeCountdownRanks:
    def test_countdown_numbers_with_dashes_and_colons(self):
        assert normalize_countdown_ranks("Three — 99 on Metacritic") == "Three... 99 on Metacritic"
        assert normalize_countdown_ranks("Five - just downloading") == "Five... just downloading"
        assert normalize_countdown_ranks("Rank #1: top pick") == "Rank #1... top pick"
        assert normalize_countdown_ranks("And one — $3.79B") == "And one... $3.79B"


class TestNormalizeCtaPolls:
    def test_comment_a_or_b_variants(self):
        assert normalize_cta_polls("Comment A or B") == "Comment, letter A, or letter B,"
        assert (
            normalize_cta_polls("Comment 'A' for yes, or 'B' for no.")
            == "Comment, letter A, for yes, or letter B, for no."
        )


class TestSlopAndDashes:
    def test_strip_em_dashes(self):
        assert strip_em_dashes("Hello — world – today") == "Hello, world, today"

    def test_detect_and_assert_slop_phrases(self):
        assert detect_slop_phrases("In this video, we look at data.") == ["In this video"]
        assert any("EM_DASH_VIOLATION" in h for h in detect_slop_phrases("Wait — what?"))
        with pytest.raises(ValueError, match="A6 AI-Slop Guard"):
            assert_no_slop_phrases("Without further ado, let's dive in.")
        assert_no_slop_phrases("Clean factual narration.")


class TestMicroPausesAndCadence:
    def test_micro_pauses(self):
        assert normalize_micro_pauses("First ; second : third....") == "First, second... third..."
        assert normalize_micro_pauses("") == ""

    def test_sentence_cadence(self):
        assert get_sentence_cadence("What happened?", is_punchline=True) == {"speed": 0.96, "pause_s": 0.26}
        assert get_sentence_cadence("Setup line.", is_punchline=False) == {"speed": 1.04, "pause_s": 0.22}
        assert get_sentence_cadence("Trailing", is_punchline=False) == {"speed": 1.04, "pause_s": 0.18}


class TestNormalizeForTtsAndChunking:
    def test_full_pipeline_and_edge_cases(self):
        assert normalize_for_tts("") == ""
        already_clean = "This sentence is already normalized."
        assert normalize_for_tts(already_clean) == already_clean
        raw = "And one — $3.79B in 24 hours; 212GB downloaded by NASA."
        assert (
            normalize_for_tts(raw)
            == "And one, 3.79 billion dollars in 24 hours, 212 gigabytes downloaded by Nah-sah."
        )

    def test_chunk_text_for_tts_respects_max_chars(self):
        text = " ".join(f"Sentence number {i} is short and clear." for i in range(25))
        chunks = chunk_text_for_tts(text, max_chars=120)
        assert len(chunks) > 1
        assert all(len(c) <= 120 for c in chunks)
