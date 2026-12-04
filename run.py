#!/usr/bin/env python3
"""Backward-compatible entry point for ``python3 run.py``.

The package lives in ``src/``; this shim keeps the historical command working
without requiring an editable install.
"""

from __future__ import annotations

import sys
from pathlib import Path

_SRC = Path(__file__).resolve().parent / "src"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

from yt_deep_transcript.cli import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())
