#!/usr/bin/env python3
"""Portable entry point for the bundled YouTube transcript engine.

This skill carries a copy of the ``yt_deep_transcript`` package in
``scripts/yt_deep_transcript``. Running this file from any working directory
makes that package importable without installing anything.
"""

from __future__ import annotations

import sys
from pathlib import Path

_SCRIPTS_DIR = Path(__file__).resolve().parent
if str(_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS_DIR))

from yt_deep_transcript.cli import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())
