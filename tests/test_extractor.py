"""Tests for the extractor parsing and chunking helpers."""

from __future__ import annotations

import pytest

from yt_deep_transcript.extractor import (
    build_chunks,
    format_timestamp,
    get_best_available_subtitle_langs,
    parse_chapters_from_description,
    parse_vtt,
    sanitize_youtube_url,
    to_seconds,
)

VIDEO_ID = "e97qxIPEmYY"


@pytest.mark.parametrize(
    "raw_url",
    [
        f"https://youtu.be/{VIDEO_ID}",
        f"https://youtu.be/{VIDEO_ID}?si=tracking-token",
        f"https://www.youtube.com/watch?v={VIDEO_ID}&t=10s",
        f"https://www.youtube.com/shorts/{VIDEO_ID}",
        f"https://www.youtube.com/embed/{VIDEO_ID}",
        f"https://m.youtube.com/watch?v={VIDEO_ID}",
        VIDEO_ID,
    ],
)
def test_sanitize_youtube_url_returns_canonical_url(raw_url: str) -> None:
    url, video_id = sanitize_youtube_url(raw_url)

    assert video_id == VIDEO_ID
    assert url == f"https://www.youtube.com/watch?v={VIDEO_ID}"


def test_sanitize_youtube_url_leaves_unknown_url_untouched() -> None:
    url, video_id = sanitize_youtube_url("https://example.com/video")

    assert video_id is None
    assert url == "https://example.com/video"


@pytest.mark.parametrize(
    ("timestamp", "expected"),
    [("00:01", 1.0), ("01:30", 90.0), ("01:02:03", 3723.0), ("00:00:01.500", 1.5)],
)
def test_to_seconds(timestamp: str, expected: float) -> None:
    assert to_seconds(timestamp) == expected


@pytest.mark.parametrize(
    ("seconds", "expected"),
    [(0, "00:00"), (65, "01:05"), (3723, "01:02:03")],
)
def test_format_timestamp(seconds: float, expected: str) -> None:
    assert format_timestamp(seconds) == expected


def test_parse_chapters_from_description() -> None:
    description = "Judul video\n00:00 Pembuka\n01:25 - Topik Utama\n12:34: Penutup\n"

    chapters = parse_chapters_from_description(description)

    assert [chapter["title"] for chapter in chapters] == ["Pembuka", "Topik Utama", "Penutup"]
    assert [chapter["timestamp"] for chapter in chapters] == ["00:00", "01:25", "12:34"]


def test_parse_chapters_requires_at_least_two_entries() -> None:
    assert parse_chapters_from_description("00:00 Hanya satu") == []


def test_get_best_available_subtitle_langs_prefers_manual_captions() -> None:
    meta = {"subtitles": {"en": [], "id": []}}

    assert get_best_available_subtitle_langs(meta) == ["id", "en"]


def test_get_best_available_subtitle_langs_prefers_original_audio() -> None:
    meta = {
        "automatic_captions": {"id-orig": [], "en": []},
        "language": "en",
    }

    assert get_best_available_subtitle_langs(meta) == ["id-orig", "en"]


def test_parse_vtt_drops_rolling_duplicates_and_markup() -> None:
    content = """WEBVTT

00:00:01.000 --> 00:00:03.000
<v>Halo semua</v>

00:00:02.000 --> 00:00:04.000
Halo semua

00:00:04.000 --> 00:00:06.000
Selamat datang
"""

    assert parse_vtt(content) == [(1.0, "Halo semua"), (4.0, "Selamat datang")]


def test_build_chunks_groups_short_cues() -> None:
    cues = [(0.0, "satu"), (10.0, "dua"), (20.0, "tiga")]

    chunks = build_chunks(cues)

    assert len(chunks) == 1
    assert chunks[0].get("text") == "satu dua tiga"
    assert chunks[0]["timestamp"] == "00:00"


def test_build_chunks_flushes_when_max_span_is_reached() -> None:
    cues = [(0.0, "awal"), (61.0, "lanjut")]

    chunks = build_chunks(cues)

    assert [chunk["text"] for chunk in chunks] == ["awal", "lanjut"]
    assert chunks[1]["timestamp"] == "01:01"


def test_build_chunks_returns_empty_for_no_cues() -> None:
    assert build_chunks([]) == []
