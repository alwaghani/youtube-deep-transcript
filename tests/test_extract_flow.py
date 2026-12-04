"""End-to-end tests for the extraction orchestration (no network involved)."""

from __future__ import annotations

import json
import subprocess
from collections.abc import Sequence
from pathlib import Path

import pytest

from yt_deep_transcript import extractor
from yt_deep_transcript.exceptions import ExtractionError

VTT_CONTENT = """WEBVTT

00:00:01.000 --> 00:00:03.000
Halo

00:00:05.000 --> 00:00:07.000
Dunia
"""

METADATA = {
    "id": "e97qxIPEmYY",
    "title": "Video Uji",
    "channel": "Kanal Uji",
    "uploader_url": "https://www.youtube.com/@kanal",
    "upload_date": "20261203",
    "view_count": 1234,
    "thumbnail": "https://img.example/thumb.jpg",
    "duration": 120,
    "duration_string": "2:00",
    "description": "Deskripsi video",
}


@pytest.fixture
def allow_binaries(monkeypatch: pytest.MonkeyPatch) -> None:
    """Pretend that yt-dlp and node are installed."""
    monkeypatch.setattr(extractor.shutil, "which", lambda name: f"/usr/bin/{name}")


def _completed(
    command: Sequence[str], stdout: str = "", stderr: str = "", returncode: int = 0
) -> subprocess.CompletedProcess[str]:
    return subprocess.CompletedProcess(list(command), returncode, stdout, stderr)


def test_extract_subtitles_happy_path(
    allow_binaries: None, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    def fake_run(
        command: Sequence[str], *, timeout: float = 180.0
    ) -> subprocess.CompletedProcess[str]:
        if "-j" in command:
            return _completed(command, stdout=json.dumps(METADATA))
        out_template = command[command.index("-o") + 1]
        Path(out_template.replace(".%(ext)s", ".id.vtt")).write_text(VTT_CONTENT, encoding="utf-8")
        return _completed(command)

    monkeypatch.setattr(extractor, "_run_command", fake_run)
    output_json = tmp_path / "result.json"

    result = extractor.extract_subtitles("https://youtu.be/e97qxIPEmYY", output_json=output_json)

    assert result["metadata"]["title"] == "Video Uji"
    assert result["metadata"]["url"] == "https://www.youtube.com/watch?v=e97qxIPEmYY"
    assert result["total_chunks"] == 1
    assert result["chunks"][0]["text"] == "Halo Dunia"
    saved = json.loads(output_json.read_text(encoding="utf-8"))
    assert saved["metadata"]["id"] == "e97qxIPEmYY"


def test_extract_subtitles_raises_when_no_captions(
    allow_binaries: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    def fake_run(
        command: Sequence[str], *, timeout: float = 180.0
    ) -> subprocess.CompletedProcess[str]:
        if "-j" in command:
            return _completed(command, stdout=json.dumps(METADATA))
        return _completed(command)

    monkeypatch.setattr(extractor, "_run_command", fake_run)

    with pytest.raises(ExtractionError, match="Tidak ada takarir"):
        extractor.extract_subtitles("https://youtu.be/e97qxIPEmYY")


def test_extract_subtitles_reports_metadata_failure(
    allow_binaries: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    def fake_run(
        command: Sequence[str], *, timeout: float = 180.0
    ) -> subprocess.CompletedProcess[str]:
        return _completed(command, stderr="video tidak tersedia", returncode=1)

    monkeypatch.setattr(extractor, "_run_command", fake_run)

    with pytest.raises(ExtractionError, match="video tidak tersedia"):
        extractor.extract_subtitles("https://youtu.be/e97qxIPEmYY")


def test_extract_subtitles_reports_invalid_metadata_json(
    allow_binaries: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    def fake_run(
        command: Sequence[str], *, timeout: float = 180.0
    ) -> subprocess.CompletedProcess[str]:
        return _completed(command, stdout="bukan json")

    monkeypatch.setattr(extractor, "_run_command", fake_run)

    with pytest.raises(ExtractionError, match="bukan JSON yang valid"):
        extractor.extract_subtitles("https://youtu.be/e97qxIPEmYY")


def test_require_binary_raises_when_missing(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(extractor.shutil, "which", lambda name: None)

    with pytest.raises(ExtractionError, match="tidak ditemukan di PATH"):
        extractor._require_binary("yt-dlp", "pasang dulu")


def test_run_command_wraps_missing_binary() -> None:
    with pytest.raises(ExtractionError, match="tidak ditemukan"):
        extractor._run_command(["perintah-yang-tidak-ada-xyz"])


def test_pick_subtitle_file_follows_requested_language_order() -> None:
    files = [Path("yt_sub_1.en.vtt"), Path("yt_sub_1.id.vtt")]

    assert extractor._pick_subtitle_file(files, "id,en").name == "yt_sub_1.id.vtt"
    assert extractor._pick_subtitle_file(files, "fr,en").name == "yt_sub_1.en.vtt"
