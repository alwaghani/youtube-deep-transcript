"""YouTube Deep Transcript & Layman Explainer Engine."""

from __future__ import annotations

from .exceptions import ExtractionError, TranscriptError
from .extractor import extract_subtitles, sanitize_youtube_url
from .formatter import (
    format_transcript_document,
    format_upload_date,
    format_view_count,
)

__version__ = "1.0.0"

__all__ = [
    "ExtractionError",
    "TranscriptError",
    "__version__",
    "extract_subtitles",
    "format_transcript_document",
    "format_upload_date",
    "format_view_count",
    "sanitize_youtube_url",
]
