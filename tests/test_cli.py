"""Tests for the command-line interface."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from yt_deep_transcript import cli
from yt_deep_transcript.exceptions import ExtractionError
from yt_deep_transcript.extractor import TranscriptResult

SAMPLE_RESULT = TranscriptResult(
    metadata={
        "title": "Judul Uji",
        "duration_string": "1:00",
        "url": "https://www.youtube.com/watch?v=e97qxIPEmYY",
        "channel": "Kanal Uji",
        "chapters": [],
    },
    total_chunks=1,
    chunks=[{"timestamp": "00:00", "seconds": 0.0, "text": "Halo dunia"}],
)


@pytest.fixture
def fake_extract(monkeypatch: pytest.MonkeyPatch) -> None:
    """Replace the network-backed extractor with a deterministic sample."""
    monkeypatch.setattr(cli, "extract_subtitles", lambda *args, **kwargs: SAMPLE_RESULT)


def test_sanitize_filename() -> None:
    assert cli.sanitize_filename("Judul: Video / Uji?") == "judul-video--uji"


def test_cli_writes_json(fake_extract: None, tmp_path: Path) -> None:
    out_file = tmp_path / "hasil.json"

    exit_code = cli.main(["https://youtu.be/e97qxIPEmYY", "--json-only", "--out", str(out_file)])

    assert exit_code == 0
    data = json.loads(out_file.read_text(encoding="utf-8"))
    assert data["metadata"]["title"] == "Judul Uji"
    assert data["chunks"][0]["text"] == "Halo dunia"


def test_cli_writes_markdown(fake_extract: None, tmp_path: Path) -> None:
    out_file = tmp_path / "hasil.md"

    exit_code = cli.main(["https://youtu.be/e97qxIPEmYY", "--out", str(out_file)])

    assert exit_code == 0
    document = out_file.read_text(encoding="utf-8")
    assert "# Transkrip Dialog: Judul Uji" in document
    assert "**[00:00]** Halo dunia" in document


def test_cli_uses_outputs_directory_by_default(
    fake_extract: None, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.chdir(tmp_path)

    exit_code = cli.main(["https://youtu.be/e97qxIPEmYY", "--json-only"])

    assert exit_code == 0
    assert (tmp_path / "outputs" / "judul-uji.json").is_file()


def test_cli_returns_error_code_on_extraction_failure(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    def fail(*args: object, **kwargs: object) -> TranscriptResult:
        raise ExtractionError("tidak ada takarir")

    monkeypatch.setattr(cli, "extract_subtitles", fail)

    exit_code = cli.main(["https://youtu.be/e97qxIPEmYY"])

    assert exit_code == 1
    assert "tidak ada takarir" in capsys.readouterr().err
