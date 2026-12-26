"""Unit coverage for the script-to-Whisper caption aligner.

The aligner is stdlib-only, so it is loaded by path (matching
tests/test_tts_normalizer.py) and exercised with synthetic Whisper word
timings. No audio, network, or Faster-Whisper install is required.
"""

import importlib.util
from pathlib import Path

import pytest


MODULE_PATH = (
    Path(__file__).resolve().parents[1]
    / "engine"
    / "captions"
    / "align_script_to_whisper.py"
)
spec = importlib.util.spec_from_file_location("align_script_to_whisper", MODULE_PATH)
assert spec is not None and spec.loader is not None
aligner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(aligner)


def whisper(words, start=0.0, duration=0.3, gap=0.05):
    """Build evenly timed Whisper-style word dicts."""
    timed = []
    t = start
    for word in words:
        timed.append(
            {"word": word, "start": round(t, 3), "end": round(t + duration, 3)}
        )
        t += duration + gap
    return timed


def chunk_texts(result):
    return [chunk["text"] for chunk in result["chunks"]]


# ---------------------------------------------------------------------------
# sanitize_script_tokens: currency and numeric tokens stay intact
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("$3.79B", "$3.79B"),
        ("$50M budget", "$50M budget"),
        ("$100", "$100"),
        ("$0.75", "$0.75"),
        ("paid $50k today", "Paid $50k today"),
        ("Number 1 — $3.79 billion", "Number 1 — $3.79 billion"),
    ],
)
def test_sanitize_preserves_currency_tokens(source, expected):
    assert aligner.sanitize_script_tokens(source) == expected


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("1,700+ copies", "1,700+ copies"),
        ("10,000 hours", "10,000 hours"),
        ("212GB", "212GB"),
        ("60fps", "60fps"),
        ("100%", "100%"),
        ("32.5M users", "32.5M users"),
        ("132M", "132M"),
        ("version 2.5 released", "Version 2.5 released"),
        ("score 99/100 today", "Score 99/100 today"),
        ("GTA 6", "GTA 6"),
        ("PS5", "PS5"),
        ("in 2025 sales", "In 2025 sales"),
        ("4K", "4K"),
        ("1080p", "1080p"),
    ],
)
def test_sanitize_preserves_numeric_and_unit_tokens(source, expected):
    assert aligner.sanitize_script_tokens(source) == expected


# ---------------------------------------------------------------------------
# sanitize_script_tokens: punctuation spacing and glued tokens
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("hello.world", "Hello. World"),
        ("hello,world", "Hello, world"),
        ("what?Really!Yes", "What? Really! Yes"),
        ("day.Three", "Day. Three"),
        ("records,it", "Records, it"),
        ("Wait...what happened;really:yes", "Wait... What happened; really: yes"),
        ("ever.2", "Ever. 2"),
    ],
)
def test_sanitize_fixes_punctuation_spacing(source, expected):
    assert aligner.sanitize_script_tokens(source) == expected


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("moment1.", "Moment 1."),
        ("moment1", "Moment 1"),
        ("rank#1", "Rank #1"),
        ("item10 done", "Item 10 done"),
        ("top10 list", "Top 10 list"),
    ],
)
def test_sanitize_unglues_letter_number_tokens(source, expected):
    assert aligner.sanitize_script_tokens(source) == expected


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("", ""),
        ("   ", ""),
        ("hello  world", "Hello world"),
        ("  padded  text  ", "Padded text"),
        ("hello world", "Hello world"),
    ],
)
def test_sanitize_empty_and_whitespace(source, expected):
    assert aligner.sanitize_script_tokens(source) == expected


# ---------------------------------------------------------------------------
# sanitize_script_tokens: countdown rank / stat separation
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("Three — 99 on Metacritic", "Three — 99 on Metacritic"),
        ("Three 99 on Metacritic", "Three — 99 on Metacritic"),
        ("Five - 10 copies", "Five — 10 copies"),
        ("five—10 copies", "Five — 10 copies"),
        ("number 2 - 500 copies", "Number 2 — 500 copies"),
        ("And one — 99 copies", "And one — 99 copies"),
        ("DAY. 399 on Metacritic", "DAY. Three — 99 on Metacritic"),
        # A rank word with no following stat is left alone.
        ("Three cheers for you", "Three cheers for you"),
        ("Rank #2: runner up", "Rank #2: runner up"),
    ],
)
def test_sanitize_countdown_rank_separation(source, expected):
    assert aligner.sanitize_script_tokens(source) == expected


# ---------------------------------------------------------------------------
# clean_token / is_sentence_terminator / is_rank_marker
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("token", "expected"),
    [
        ("Hello,", "hello"),
        ("$3.79B", "379b"),
        ("#1", "1"),
        ("don't", "dont"),
        ("", ""),
    ],
)
def test_clean_token(token, expected):
    assert aligner.clean_token(token) == expected


@pytest.mark.parametrize(
    ("word", "expected"),
    [
        ("end.", True),
        ("wow!", True),
        ("what?", True),
        ("mid,", False),
        ("word", False),
        ("end. ", True),
    ],
)
def test_is_sentence_terminator(word, expected):
    assert aligner.is_sentence_terminator(word) is expected


@pytest.mark.parametrize(
    "word",
    ["1", "1.", "9", "9.", "#1", "#9", "Five", "five", "ONE", "Number", "Rank"],
)
def test_is_rank_marker_inside_boundaries(word):
    assert aligner.is_rank_marker(word) is True


@pytest.mark.parametrize(
    "word",
    # Just outside the single-digit countdown range, plus non-rank words.
    ["0", "0.", "10", "10.", "#0", "#10", "Six", "hello", "#", ""],
)
def test_is_rank_marker_outside_boundaries(word):
    assert aligner.is_rank_marker(word) is False


def test_is_rank_marker_compound_phrases():
    # "And one" / "Number 1" / "Rank #2" are single markers: the first
    # word starts the marker, the following token does not start a new one.
    assert aligner.is_rank_marker("And", "one") is True
    assert aligner.is_rank_marker("And", "two") is False
    assert aligner.is_rank_marker("And") is False
    assert aligner.is_rank_marker("one", "", "And") is False
    assert aligner.is_rank_marker("1", "", "Number") is False
    assert aligner.is_rank_marker("#2", "", "Rank") is False


# ---------------------------------------------------------------------------
# align_tokens_to_whisper: empty inputs
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("script", ["", "   "])
def test_align_empty_script(script):
    result = aligner.align_tokens_to_whisper(script, whisper(["hello"]))
    assert result == {"words": [], "chunks": []}


def test_align_empty_whisper_transcript():
    result = aligner.align_tokens_to_whisper("Hello world", [])
    assert result == {"words": [], "chunks": []}


def test_align_both_empty():
    assert aligner.align_tokens_to_whisper("", []) == {"words": [], "chunks": []}


# ---------------------------------------------------------------------------
# align_tokens_to_whisper: basic timing, frames, chunking
# ---------------------------------------------------------------------------


def test_align_basic_words_and_frames():
    result = aligner.align_tokens_to_whisper(
        "Hello brave new world", whisper(["hello", "brave", "new", "world"])
    )
    assert [(w["w"], w["s"], w["e"]) for w in result["words"]] == [
        ("Hello", 0.0, 0.3),
        ("brave", 0.35, 0.65),
        ("new", 0.7, 1.0),
        ("world", 1.05, 1.35),
    ]
    assert result["words"][0]["start_frame"] == 0
    assert result["words"][0]["end_frame"] == 18  # 0.3s at the default 60fps
    # Default capacity is three words per chunk.
    assert chunk_texts(result) == ["Hello brave new", "world"]
    assert [c["chunk_index"] for c in result["chunks"]] == [0, 1]
    assert [c["chunkIndex"] for c in result["chunks"]] == [0, 1]


def test_align_respects_fps_for_frames():
    result = aligner.align_tokens_to_whisper(
        "Hello world", whisper(["hello", "world"]), fps=30
    )
    assert result["words"][0]["end_frame"] == 9
    assert result["words"][1]["start_frame"] == 10  # round(0.35 * 30)


def test_align_words_per_chunk_one():
    result = aligner.align_tokens_to_whisper(
        "Alpha beta gamma", whisper(["alpha", "beta", "gamma"]), words_per_chunk=1
    )
    assert chunk_texts(result) == ["Alpha", "beta", "gamma"]


def test_align_first_word_and_chunk_start_at_zero():
    # Even when Whisper's first timestamp is late, word/chunk 0 start at 0.0
    # so the opening caption is never clipped.
    result = aligner.align_tokens_to_whisper(
        "Hello world again", whisper(["hello", "world", "again"], start=2.0)
    )
    assert result["words"][0]["s"] == 0.0
    assert result["words"][0]["start_frame"] == 0
    assert result["chunks"][0]["start"] == 0.0
    assert result["chunks"][0]["start_frame"] == 0


def test_align_accepts_short_whisper_keys():
    result = aligner.align_tokens_to_whisper(
        "Hello world",
        [{"w": "hello", "s": 0.0, "e": 0.4}, {"w": "world", "s": 0.5, "e": 0.9}],
    )
    assert [(w["w"], w["s"], w["e"]) for w in result["words"]] == [
        ("Hello", 0.0, 0.4),
        ("world", 0.5, 0.9),
    ]


def test_align_skips_extra_whisper_words():
    result = aligner.align_tokens_to_whisper(
        "Alpha gamma", whisper(["alpha", "um", "uh", "gamma"])
    )
    assert [(w["w"], w["s"]) for w in result["words"]] == [
        ("Alpha", 0.0),
        ("gamma", 1.05),
    ]


def test_align_interpolates_dropped_whisper_word():
    # "missing" has no Whisper match, so it is interpolated after "Alpha"
    # and the following matched word is clamped to stay monotonic.
    result = aligner.align_tokens_to_whisper(
        "Alpha missing gamma", whisper(["alpha", "gamma"])
    )
    assert [(w["w"], w["s"], w["e"]) for w in result["words"]] == [
        ("Alpha", 0.0, 0.3),
        ("missing", 0.34, 0.54),
        ("gamma", 0.56, 0.65),
    ]


def test_align_clamps_tiny_and_overlapping_durations():
    tiny = aligner.align_tokens_to_whisper(
        "Hi there friend",
        [
            {"word": "hi", "start": 0.0, "end": 0.01},
            {"word": "there", "start": 0.02, "end": 0.03},
            {"word": "friend", "start": 0.04, "end": 0.05},
        ],
    )
    assert [(w["s"], w["e"]) for w in tiny["words"]] == [
        (0.0, 0.12),
        (0.14, 0.26),
        (0.28, 0.4),
    ]

    overlapping = aligner.align_tokens_to_whisper(
        "Alpha beta gamma",
        [
            {"word": "alpha", "start": 0.0, "end": 0.6},
            {"word": "beta", "start": 0.3, "end": 0.9},
            {"word": "gamma", "start": 0.5, "end": 1.2},
        ],
    )
    starts = [w["s"] for w in overlapping["words"]]
    assert starts == sorted(starts)
    assert [(w["s"], w["e"]) for w in overlapping["words"]] == [
        (0.0, 0.6),
        (0.62, 0.9),
        (0.92, 1.2),
    ]


def test_align_preserves_currency_and_numeric_tokens():
    result = aligner.align_tokens_to_whisper(
        "It made $3.79B in 2025 sales",
        whisper(["it", "made", "3", "79b", "in", "2025", "sales"]),
    )
    assert "$3.79B" in [w["w"] for w in result["words"]]
    assert chunk_texts(result) == ["It made $3.79B", "in 2025 sales"]


def test_align_unglues_script_tokens_before_matching():
    result = aligner.align_tokens_to_whisper(
        "moment1. rank#1 wins", whisper(["moment", "1", "rank", "1", "wins"])
    )
    assert [w["w"] for w in result["words"]] == ["Moment", "1.", "Rank", "#1", "wins"]
    assert chunk_texts(result) == ["Moment", "1.", "Rank #1 wins"]


# ---------------------------------------------------------------------------
# align_tokens_to_whisper: hard chunk boundaries (sentence / rank)
# ---------------------------------------------------------------------------


def test_align_splits_after_sentence_terminator():
    result = aligner.align_tokens_to_whisper(
        "First sentence ends. Second starts here",
        whisper(["first", "sentence", "ends", "second", "starts", "here"]),
    )
    assert chunk_texts(result) == ["First sentence ends.", "Second starts here"]


def test_align_countdown_ranks_start_new_chunks():
    script = "Five games. Four games. Three games. Two games. And one winner"
    result = aligner.align_tokens_to_whisper(
        script, whisper(script.lower().replace(".", "").split())
    )
    assert chunk_texts(result) == [
        "Five games.",
        "Four games.",
        "Three games.",
        "Two games.",
        "And one winner",
    ]


def test_align_rank_marker_never_shares_chunk_with_previous_sentence():
    result = aligner.align_tokens_to_whisper(
        "Intro words here. Five big games. Four more games",
        whisper(
            ["intro", "words", "here", "five", "big", "games", "four", "more", "games"]
        ),
    )
    assert chunk_texts(result) == [
        "Intro words here.",
        "Five big games.",
        "Four more games",
    ]


@pytest.mark.parametrize(
    ("script", "spoken", "expected"),
    [
        (
            "Countdown starts now Number 1 winner",
            ["countdown", "starts", "now", "number", "1", "winner"],
            ["Countdown starts now", "Number 1 winner"],
        ),
        (
            "Countdown starts now #1 winner",
            ["countdown", "starts", "now", "1", "winner"],
            ["Countdown starts now", "#1 winner"],
        ),
        (
            "Last entry now. And one winner takes all",
            ["last", "entry", "now", "and", "one", "winner", "takes", "all"],
            ["Last entry now.", "And one winner", "takes all"],
        ),
    ],
)
def test_align_compound_rank_markers(script, spoken, expected):
    result = aligner.align_tokens_to_whisper(script, whisper(spoken))
    assert chunk_texts(result) == expected


@pytest.mark.parametrize(
    ("token", "splits"),
    [
        ("9.", True),   # just inside the single-digit rank range
        ("#9", True),
        ("10.", False),  # just outside it: no hard boundary
        ("#10", False),
        ("0.", False),
        ("Six", False),  # countdown words only run Five..One
    ],
)
def test_align_rank_boundary_tokens(token, splits):
    script = f"Intro words {token} big games"
    spoken = ["intro", "words", token.strip(".#").lower(), "big", "games"]
    result = aligner.align_tokens_to_whisper(
        script, whisper(spoken), words_per_chunk=10
    )
    if splits:
        assert result["chunks"][0]["text"] == "Intro words"
        assert result["chunks"][1]["text"].startswith(token)
    else:
        # No hard boundary before the token: it stays in the first chunk.
        # ("10."/"0." still end that chunk via the sentence-terminator rule.)
        assert token in result["chunks"][0]["text"]
        assert not any(
            chunk["text"].startswith(token) for chunk in result["chunks"][1:]
        )


def test_align_rank_at_start_creates_no_empty_chunk():
    result = aligner.align_tokens_to_whisper(
        "Five big games today", whisper(["five", "big", "games", "today"])
    )
    assert chunk_texts(result) == ["Five big games", "today"]


# ---------------------------------------------------------------------------
# align_tokens_to_whisper: 40ms chunk boundary gap
# ---------------------------------------------------------------------------


def test_align_enforces_40ms_gap_between_chunks():
    # Back-to-back words: the first chunk's end is pulled back so the cut
    # boundary keeps a clean 40ms gap, and its last word is clamped too.
    timed = [
        {"word": word, "start": i * 0.5, "end": i * 0.5 + 0.5}
        for i, word in enumerate(["alpha", "beta", "gamma", "delta"])
    ]
    result = aligner.align_tokens_to_whisper(
        "Alpha beta gamma delta", timed, words_per_chunk=2
    )
    assert [(c["text"], c["start"], c["end"]) for c in result["chunks"]] == [
        ("Alpha beta", 0.0, 0.96),
        ("gamma delta", 1.0, 2.0),
    ]
    assert result["chunks"][0]["words"][-1]["e"] == 0.96


@pytest.mark.parametrize(
    ("next_start", "expected_first_end"),
    [
        (0.53, 0.49),  # gap would be 30ms: clamped to exactly 40ms
        (0.54, 0.5),   # gap is exactly 40ms: left untouched
        (0.55, 0.5),   # gap already exceeds 40ms: left untouched
    ],
)
def test_align_chunk_gap_boundary(next_start, expected_first_end):
    result = aligner.align_tokens_to_whisper(
        "Alpha beta",
        [
            {"word": "alpha", "start": 0.0, "end": 0.5},
            {"word": "beta", "start": next_start, "end": next_start + 0.5},
        ],
        words_per_chunk=1,
    )
    assert result["chunks"][0]["end"] == expected_first_end
    gap = result["chunks"][1]["start"] - result["chunks"][0]["end"]
    assert round(gap, 3) >= 0.04


def test_align_chunk_gap_invariant_across_countdown():
    script = "Five games. Four games. Three games. Two games. And one winner"
    spoken = script.lower().replace(".", "").split()
    # Zero-gap timings force every boundary through the clamp.
    timed = [
        {"word": word, "start": i * 0.3, "end": i * 0.3 + 0.3}
        for i, word in enumerate(spoken)
    ]
    result = aligner.align_tokens_to_whisper(script, timed)
    chunks = result["chunks"]
    assert len(chunks) == 5
    for current, following in zip(chunks, chunks[1:]):
        assert round(following["start"] - current["end"], 3) >= 0.04
