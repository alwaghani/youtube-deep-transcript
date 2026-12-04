#!/usr/bin/env python3
"""Skill helper: fetch, clean, and chunk YouTube subtitles."""

from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
SRC_DIR = REPO_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from yt_deep_transcript.exceptions import ExtractionError  # noqa: E402
from yt_deep_transcript.extractor import extract_subtitles  # noqa: E402


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(
            "Usage: extract_youtube_subs.py <YOUTUBE_URL> "
            "[output_json_path] [sub_langs]"
        )
        return 1

    url = argv[1]
    out_path = argv[2] if len(argv) > 2 else None
    langs = argv[3] if len(argv) > 3 else "id-orig,id,en"

    try:
        result = extract_subtitles(url, sub_langs=langs, output_json=out_path)
    except ExtractionError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    metadata = result["metadata"]
    print(
        f"Extracted {result['total_chunks']} chunks from "
        f"'{metadata.get('title', '')}' ({metadata.get('duration_string', '')})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
