"""Markdown document formatters for deep transcripts.

Assembles a clickable thumbnail banner, rich metadata, chapter listings,
executive summary, glossary, and the full dialogue.
"""

from __future__ import annotations

from typing import Any

from .extractor import VideoMetadata

_MONTHS = (
    "Januari",
    "Februari",
    "Maret",
    "April",
    "Mei",
    "Juni",
    "Juli",
    "Agustus",
    "September",
    "Oktober",
    "November",
    "Desember",
)


def format_upload_date(raw_date: str) -> str:
    """Format ``YYYYMMDD`` as a localized date, e.g. ``3 Desember 2026``."""
    if not raw_date or len(raw_date) != 8:
        return raw_date or ""
    try:
        year = raw_date[:4]
        month_index = int(raw_date[4:6]) - 1
        day = str(int(raw_date[6:8]))
        if 0 <= month_index < 12:
            return f"{day} {_MONTHS[month_index]} {year}"
        return f"{year}-{raw_date[4:6]}-{raw_date[6:8]}"
    except (ValueError, IndexError):
        return raw_date


def format_view_count(views: int | str | None) -> str:
    """Format a view count with Indonesian thousands separators, e.g. ``166.457 tayangan``."""
    if not views:
        return ""
    try:
        return f"{int(views):,}".replace(",", ".") + " tayangan"
    except (ValueError, TypeError):
        return f"{views} tayangan"


def format_transcript_document(
    metadata: VideoMetadata | dict[str, Any],
    summary_markdown: str = "",
    glossary_markdown: str = "",
    dialogue_markdown: str = "",
) -> str:
    """Assemble a complete Markdown transcript document."""
    title = metadata.get("title", "Transkrip Video")
    channel = metadata.get("channel", "YouTube")
    channel_url = metadata.get("channel_url", "")
    duration = metadata.get("duration_string", "")
    url = metadata.get("url", "")
    thumbnail = metadata.get("thumbnail", "")
    upload_date = format_upload_date(metadata.get("upload_date", ""))
    view_count = format_view_count(metadata.get("view_count"))
    chapters = metadata.get("chapters", [])

    document: list[str] = [f"# Transkrip Dialog: {title}\n"]

    if thumbnail:
        document.append(f"[![Thumbnail Banner]({thumbnail})]({url})\n")

    channel_display = f"[{channel}]({channel_url})" if channel_url else channel
    document.append(f"- **Channel (Saluran)**: {channel_display}")
    if upload_date:
        document.append(f"- **Tanggal Tayang**: {upload_date}")
    if duration:
        document.append(f"- **Durasi**: {duration}")
    if view_count:
        document.append(f"- **Total Penayangan**: {view_count}")
    document.append(f"- **URL Video**: {url}")
    document.append("\n---")

    if chapters:
        document.append("\n## 📑 Daftar Bab Video (Chapters)\n")
        for chapter in chapters:
            timestamp = chapter.get("timestamp", "00:00")
            chapter_title = chapter.get("title", "")
            document.append(f"- **[{timestamp}]** {chapter_title}")
        document.append("\n---")

    if summary_markdown.strip():
        document.append("\n## 🧭 Panduan Membaca & Intisari Pembahasan (Executive Summary)\n")
        document.append(summary_markdown.strip())
        document.append("\n---")

    if glossary_markdown.strip():
        document.append("\n## 📚 Kamus Istilah & Konsep Penting (Glossary)\n")
        document.append(glossary_markdown.strip())
        document.append("\n---")

    document.append("\n## 💬 Dialog Lengkap\n")
    document.append(dialogue_markdown.strip())
    document.append("\n")

    return "\n".join(document)
