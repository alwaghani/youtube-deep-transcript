"""Exception types for the YouTube transcript engine."""

from __future__ import annotations


class TranscriptError(Exception):
    """Base class for all errors raised by this package."""


class ExtractionError(TranscriptError):
    """Raised when subtitles or metadata cannot be extracted from a video."""
