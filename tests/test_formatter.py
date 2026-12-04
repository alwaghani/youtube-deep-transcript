"""Tests for the Markdown formatter."""

from __future__ import annotations

from yt_deep_transcript.formatter import (
    format_transcript_document,
    format_upload_date,
    format_view_count,
)


def test_format_upload_date_localizes_month() -> None:
    assert format_upload_date("20261203") == "3 Desember 2026"


def test_format_upload_date_keeps_invalid_input() -> None:
    assert format_upload_date("") == ""
    assert format_upload_date("2026-12-03") == "2026-12-03"
    assert format_upload_date("20261340") == "2026-13-40"


def test_format_view_count_uses_dots() -> None:
    assert format_view_count(166457) == "166.457 tayangan"
    assert format_view_count("2500") == "2.500 tayangan"


def test_format_view_count_handles_empty_values() -> None:
    assert format_view_count(None) == ""
    assert format_view_count(0) == ""
    assert format_view_count("banyak") == "banyak tayangan"


def test_format_transcript_document_assembles_all_sections() -> None:
    metadata = {
        "title": "Judul Uji",
        "channel": "Kanal Uji",
        "channel_url": "https://www.youtube.com/@kanal",
        "upload_date": "20261203",
        "duration_string": "13:25",
        "view_count": 1000,
        "thumbnail": "https://img.example/thumb.jpg",
        "url": "https://www.youtube.com/watch?v=abc12345678",
        "chapters": [{"title": "Pembuka", "timestamp": "00:00"}],
    }

    document = format_transcript_document(
        metadata,
        summary_markdown="Ringkasan.",
        glossary_markdown="Istilah.",
        dialogue_markdown="**[00:00] Host:** Halo.",
    )

    assert document.startswith("# Transkrip Dialog: Judul Uji")
    assert "[![Thumbnail Banner](https://img.example/thumb.jpg)]" in document
    assert "[Kanal Uji](https://www.youtube.com/@kanal)" in document
    assert "3 Desember 2026" in document
    assert "1.000 tayangan" in document
    assert "## 📑 Daftar Bab Video (Chapters)" in document
    assert "## 🧭 Panduan Membaca" in document
    assert "Ringkasan." in document
    assert "## 📚 Kamus Istilah" in document
    assert "Istilah." in document
    assert "## 💬 Dialog Lengkap" in document
    assert "**[00:00] Host:** Halo." in document


def test_format_transcript_document_omits_optional_sections() -> None:
    document = format_transcript_document({}, dialogue_markdown="Teks.")

    assert document.startswith("# Transkrip Dialog: Transkrip Video")
    assert "Daftar Bab" not in document
    assert "Executive Summary" not in document
    assert "Glossary" not in document
    assert "Teks." in document
