"""Subtitle and metadata extraction for YouTube videos.

The extractor drives ``yt-dlp`` (with the Node.js runtime) to fetch metadata and
captions without downloading the video itself. Captions are cleaned of rolling
duplicate cues and grouped into conversation-sized chunks.
"""

from __future__ import annotations

import json
import logging
import os
import re
import shutil
import subprocess
import tempfile
from collections.abc import Iterable, Sequence
from pathlib import Path
from typing import Any, TypedDict

from .exceptions import ExtractionError

logger = logging.getLogger(__name__)

DEFAULT_SUB_LANGS = "id-orig,id,en"

_VIDEO_ID_RE = re.compile(r"^[a-zA-Z0-9_-]{11}$")
_URL_PATTERNS = (
    re.compile(r"(?:youtu\.be/|v/|u/\w/|embed/|shorts/)([a-zA-Z0-9_-]{11})"),
    re.compile(r"[?&]v=([a-zA-Z0-9_-]{11})"),
)
_CUE_RE = re.compile(
    r"(\d{2}:\d{2}(?::\d{2})?\.\d{3}) --> (\d{2}:\d{2}(?::\d{2})?\.\d{3})[^\n]*\n"
    r"([\s\S]*?)(?=\n\d{2}:\d{2}(?::\d{2})?\.\d{3} -->|\Z)"
)
_CHAPTER_RE = re.compile(r"(?:^|\n)\s*(\d{1,2}:\d{2}(?::\d{2})?)\s*[-–:]?\s*([^\n\r]+)")


class Chapter(TypedDict, total=False):
    """A single video chapter marker."""

    title: str
    start_time: float
    end_time: float | None
    timestamp: str


class Chunk(TypedDict):
    """A block of dialogue starting at ``seconds``."""

    timestamp: str
    seconds: float
    text: str


class VideoMetadata(TypedDict, total=False):
    """Metadata collected from ``yt-dlp -j``."""

    id: str
    title: str
    channel: str
    channel_url: str
    upload_date: str
    view_count: int | None
    thumbnail: str
    duration_seconds: float
    duration_string: str
    url: str
    chapters: list[Chapter]
    description: str


class TranscriptResult(TypedDict):
    """Complete extraction result."""

    metadata: VideoMetadata
    total_chunks: int
    chunks: list[Chunk]


def sanitize_youtube_url(url: str) -> tuple[str, str | None]:
    """Normalize a YouTube URL and return ``(canonical_url, video_id)``.

    Strips tracking parameters, accepts short links, Shorts, mobile, embed, and
    bare 11-character video IDs.
    """
    url = url.strip()
    if _VIDEO_ID_RE.match(url):
        return f"https://www.youtube.com/watch?v={url}", url

    for pattern in _URL_PATTERNS:
        match = pattern.search(url)
        if match:
            video_id = match.group(1)
            return f"https://www.youtube.com/watch?v={video_id}", video_id

    return url, None


def to_seconds(timestamp: str) -> float:
    """Convert ``MM:SS`` or ``HH:MM:SS`` (with optional milliseconds) to seconds."""
    parts = timestamp.split(":")
    if len(parts) == 3:
        hours, minutes, seconds = parts
        return int(hours) * 3600 + int(minutes) * 60 + float(seconds)
    if len(parts) == 2:
        minutes, seconds = parts
        return int(minutes) * 60 + float(seconds)
    return 0.0


def format_timestamp(seconds: float) -> str:
    """Format a number of seconds as ``MM:SS``, or ``HH:MM:SS`` past one hour."""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    if hours > 0:
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    return f"{minutes:02d}:{secs:02d}"


def parse_chapters_from_description(description: str) -> list[Chapter]:
    """Extract chapters from timestamps listed in the video description.

    Example lines: ``01:25 - Topik Pembahasan``. Returns an empty list unless at
    least two valid chapters are found.
    """
    matches = _CHAPTER_RE.findall(description)
    chapters: list[Chapter] = []
    for timestamp, title in matches:
        cleaned_title = title.strip()
        if len(cleaned_title) < 2 or cleaned_title.isdigit():
            continue
        start_seconds = to_seconds(timestamp)
        chapters.append(
            Chapter(
                title=cleaned_title,
                start_time=start_seconds,
                timestamp=format_timestamp(start_seconds),
            )
        )
    return chapters if len(chapters) >= 2 else []


def get_best_available_subtitle_langs(meta: dict[str, Any]) -> list[str]:
    """Return the most reliable subtitle codes available for a video.

    Manual captions are preferred, then original-audio auto captions (``*-orig``)
    to avoid YouTube's machine-translation rate limits (HTTP 429).
    """
    candidates: list[str] = []
    manual_subs = list(meta.get("subtitles", {}).keys())
    if manual_subs:
        for preferred in ("id", "en"):
            for available in manual_subs:
                if available.startswith(preferred) and available not in candidates:
                    candidates.append(available)
        candidates.extend(lang for lang in manual_subs if lang not in candidates)
        return candidates

    auto_subs = meta.get("automatic_captions", {})
    candidates.extend(lang for lang in auto_subs if "-orig" in lang)

    audio_lang = meta.get("language")
    if audio_lang and audio_lang in auto_subs and audio_lang not in candidates:
        candidates.append(audio_lang)

    for common in ("id", "en"):
        if common in auto_subs and common not in candidates:
            candidates.append(common)

    return candidates


def parse_vtt(content: str) -> list[tuple[float, str]]:
    """Parse VTT cues, strip markup, and drop rolling-caption duplicates.

    YouTube's auto captions repeat the previous line while a new one scrolls in;
    only the last line of each cue is kept and consecutive duplicates are dropped.
    """
    cues = _CUE_RE.findall(content)
    cleaned: list[tuple[float, str]] = []
    last_text: str | None = None
    for start_ts, _end_ts, raw_text in cues:
        text_without_tags = re.sub(r"<[^>]+>", "", raw_text)
        lines = [line.strip() for line in text_without_tags.split("\n") if line.strip()]
        if not lines:
            continue
        newest = lines[-1]
        if newest and newest != last_text:
            last_text = newest
            cleaned.append((to_seconds(start_ts), newest))
    return cleaned


def build_chunks(
    cues: Iterable[tuple[float, str]],
    *,
    min_span: float = 30.0,
    min_words: int = 40,
    max_span: float = 60.0,
) -> list[Chunk]:
    """Group timestamped cues into natural dialogue blocks."""
    chunks: list[Chunk] = []
    current_start: float | None = None
    current_words: list[str] = []

    for seconds, text in cues:
        if current_start is None:
            current_start = seconds

        span = seconds - current_start
        should_flush = (span >= min_span and len(current_words) >= min_words) or span >= max_span
        if should_flush:
            chunks.append(
                Chunk(
                    timestamp=format_timestamp(current_start),
                    seconds=current_start,
                    text=" ".join(current_words),
                )
            )
            current_start = seconds
            current_words = [text]
        else:
            current_words.append(text)

    if current_words and current_start is not None:
        chunks.append(
            Chunk(
                timestamp=format_timestamp(current_start),
                seconds=current_start,
                text=" ".join(current_words),
            )
        )
    return chunks


def _require_binary(name: str, hint: str) -> None:
    """Raise a clear error when an external binary is missing."""
    if shutil.which(name) is None:
        raise ExtractionError(f"'{name}' tidak ditemukan di PATH. {hint}")


def _run_command(
    command: Sequence[str], *, timeout: float = 180.0
) -> subprocess.CompletedProcess[str]:
    """Run a command and translate common failures into ``ExtractionError``."""
    try:
        return subprocess.run(
            list(command),
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
    except FileNotFoundError as exc:
        raise ExtractionError(f"Perintah '{command[0]}' tidak ditemukan.") from exc
    except subprocess.TimeoutExpired as exc:
        raise ExtractionError(
            f"Perintah '{command[0]}' melebihi batas waktu {timeout:.0f} detik."
        ) from exc


def _download_subtitles(url: str, lang_query: str, workdir: Path) -> list[Path]:
    """Download VTT captions for ``lang_query`` into ``workdir``."""
    prefix = workdir / f"yt_sub_{os.getpid()}"
    command = [
        "yt-dlp",
        "--js-runtimes",
        "node",
        "--skip-download",
        "--write-auto-subs",
        "--write-subs",
        "--sub-lang",
        lang_query,
        "--sub-format",
        "vtt",
        "-o",
        f"{prefix}.%(ext)s",
        url,
    ]
    _run_command(command)
    return sorted(workdir.glob(f"{prefix.name}*.vtt"))


def _pick_subtitle_file(files: Sequence[Path], sub_langs: str) -> Path:
    """Select the downloaded subtitle file matching the requested preference."""
    for lang in sub_langs.split(","):
        lang = lang.strip()
        if not lang:
            continue
        for candidate in files:
            if f".{lang}." in candidate.name:
                return candidate
    return files[0]


def _build_metadata(meta: dict[str, Any], video_id: str | None, url: str) -> VideoMetadata:
    """Extract the metadata fields used by the formatter."""
    identifier = video_id or str(meta.get("id", ""))
    thumbnail = meta.get("thumbnail") or (
        f"https://i.ytimg.com/vi/{identifier}/maxresdefault.jpg" if identifier else ""
    )

    raw_chapters = meta.get("chapters")
    chapters: list[Chapter] = []
    if raw_chapters:
        for chapter in raw_chapters:
            start = float(chapter.get("start_time", 0) or 0)
            chapters.append(
                Chapter(
                    title=str(chapter.get("title", "")).strip(),
                    start_time=start,
                    end_time=chapter.get("end_time"),
                    timestamp=format_timestamp(start),
                )
            )
    else:
        chapters = parse_chapters_from_description(str(meta.get("description", "")))

    return VideoMetadata(
        id=identifier,
        title=str(meta.get("title", "")),
        channel=str(meta.get("channel", "")),
        channel_url=str(meta.get("uploader_url") or meta.get("channel_url") or ""),
        upload_date=str(meta.get("upload_date", "")),
        view_count=meta.get("view_count"),
        thumbnail=str(thumbnail),
        duration_seconds=float(meta.get("duration", 0) or 0),
        duration_string=str(meta.get("duration_string", "")),
        url=url,
        chapters=chapters,
        description=str(meta.get("description", ""))[:1000],
    )


def extract_subtitles(
    url: str,
    sub_langs: str = DEFAULT_SUB_LANGS,
    output_json: str | Path | None = None,
) -> TranscriptResult:
    """Extract metadata, captions, and dialogue chunks from a YouTube video.

    Args:
        url: Any common YouTube URL form, or a bare 11-character video ID.
        sub_langs: Comma-separated subtitle language preference.
        output_json: Optional path where the result is also written as JSON.

    Raises:
        ExtractionError: If ``yt-dlp``/Node.js is missing, the video cannot be
            read, or no captions are available.
    """
    _require_binary(
        "yt-dlp",
        "Pasang dengan 'pip install yt-dlp' atau lihat https://github.com/yt-dlp/yt-dlp.",
    )
    _require_binary(
        "node",
        "Pasang Node.js 20+ agar yt-dlp dapat melewati proteksi JavaScript YouTube.",
    )

    clean_url, video_id = sanitize_youtube_url(url)

    metadata_command = ["yt-dlp", "--js-runtimes", "node", "-j", clean_url]
    completed = _run_command(metadata_command)
    if completed.returncode != 0 or not completed.stdout.strip():
        stderr = completed.stderr.strip() or "tidak ada output dari yt-dlp"
        raise ExtractionError(f"Gagal mengambil metadata video: {stderr}")

    try:
        meta: dict[str, Any] = json.loads(completed.stdout.strip())
    except json.JSONDecodeError as exc:
        raise ExtractionError(f"Output metadata yt-dlp bukan JSON yang valid: {exc}") from exc

    metadata = _build_metadata(meta, video_id, clean_url)

    with tempfile.TemporaryDirectory(prefix="yt-transcript-") as temp_dir:
        workdir = Path(temp_dir)
        subtitle_files = _download_subtitles(clean_url, sub_langs, workdir)

        if not subtitle_files:
            fallbacks = get_best_available_subtitle_langs(meta)
            if fallbacks:
                fallback_query = ",".join(fallbacks[:3])
                logger.warning(
                    "Takarir bahasa '%s' tidak ditemukan; mencoba cadangan '%s'.",
                    sub_langs,
                    fallback_query,
                )
                subtitle_files = _download_subtitles(clean_url, fallback_query, workdir)

        if not subtitle_files:
            raise ExtractionError(
                "Tidak ada takarir yang tersedia untuk video ini. "
                "Pastikan video memiliki subtitle atau CC otomatis."
            )

        chosen_file = _pick_subtitle_file(subtitle_files, sub_langs)
        vtt_content = chosen_file.read_text(encoding="utf-8")

    chunks = build_chunks(parse_vtt(vtt_content))

    result = TranscriptResult(
        metadata=metadata,
        total_chunks=len(chunks),
        chunks=chunks,
    )

    if output_json is not None:
        output_path = Path(output_json)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(
            json.dumps(result, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

    return result
