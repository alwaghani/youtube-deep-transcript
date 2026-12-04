"""Allow running the CLI with ``python -m yt_deep_transcript``."""

from __future__ import annotations

from .cli import main

if __name__ == "__main__":
    raise SystemExit(main())
