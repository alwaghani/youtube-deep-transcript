"""Command-line interface for the YouTube Deep Transcript engine."""

from __future__ import annotations

import argparse
import json
import logging
import re
import sys
from collections.abc import Sequence
from pathlib import Path

from . import __version__
from .exceptions import ExtractionError
from .extractor import DEFAULT_SUB_LANGS, TranscriptResult, extract_subtitles
from .formatter import format_transcript_document

logger = logging.getLogger(__name__)


def sanitize_filename(name: str) -> str:
    """Turn a video title into a safe, lowercase file slug."""
    clean = re.sub(r'[\\/*?:"<>|]', "", name)
    clean = clean.replace(" ", "-").lower()
    return clean[:60]


def build_parser() -> argparse.ArgumentParser:
    """Build the argument parser (also reusable in tests)."""
    parser = argparse.ArgumentParser(
        prog="yt-transcript",
        description="YouTube Deep Transcript & Subtitle Extraction Tool",
    )
    parser.add_argument("url", help="YouTube video URL or 11-character video ID")
    parser.add_argument(
        "--lang",
        default=DEFAULT_SUB_LANGS,
        help=f"Preferred subtitle language codes (default: {DEFAULT_SUB_LANGS})",
    )
    parser.add_argument(
        "--out",
        type=Path,
        help="Output path (defaults to outputs/<title>.md or .json)",
    )
    parser.add_argument(
        "--json-only",
        action="store_true",
        help="Export raw chunks as JSON instead of Markdown",
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="Enable debug logging",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    return parser


def _write_markdown(result: TranscriptResult, out_file: Path) -> None:
    """Render the extracted chunks as a Markdown document."""
    dialogue_lines = [f"**[{chunk['timestamp']}]** {chunk['text']}" for chunk in result["chunks"]]
    document = format_transcript_document(
        metadata=result["metadata"],
        dialogue_markdown="\n\n".join(dialogue_lines),
    )
    out_file.write_text(document, encoding="utf-8")


def main(argv: Sequence[str] | None = None) -> int:
    """Run the CLI and return a process exit code."""
    args = build_parser().parse_args(argv)
    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(levelname)s: %(message)s",
    )

    print(f"[*] Mengekstrak data dan takarir dari: {args.url} ...")
    try:
        result = extract_subtitles(args.url, sub_langs=args.lang)
    except ExtractionError as exc:
        print(f"[!] {exc}", file=sys.stderr)
        return 1

    slug = sanitize_filename(result["metadata"].get("title", "transkrip"))
    out_file = args.out or Path("outputs") / f"{slug}.{'json' if args.json_only else 'md'}"
    out_file.parent.mkdir(parents=True, exist_ok=True)

    try:
        if args.json_only:
            out_file.write_text(
                json.dumps(result, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
        else:
            _write_markdown(result, out_file)
    except OSError as exc:
        print(f"[!] Gagal menulis file output: {exc}", file=sys.stderr)
        return 1

    print(
        "[+] Berhasil! Judul: "
        f"'{result['metadata'].get('title', '')}' "
        f"({result['metadata'].get('duration_string', '')}) | "
        f"Total: {result['total_chunks']} segmen."
    )
    print(f"[✓] {'Data JSON' if args.json_only else 'Dokumen transkrip'} tersimpan di: {out_file}")

    if not args.json_only:
        print(
            "[i] Untuk pemisahan nama penutur (speaker diarization) dan penjelasan awam, "
            "jalankan via AI Agent mengikuti panduan di AGENTS.md."
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
