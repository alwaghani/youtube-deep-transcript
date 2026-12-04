# Changelog

Semua perubahan penting pada proyek ini didokumentasikan di file ini.

Format mengikuti [Keep a Changelog](https://keepachangelog.com/id/1.1.0/) dan
proyek ini memakai [Semantic Versioning](https://semver.org/lang/id/).

## [Unreleased]

### Added

- Skill portabel `youtube-transcript-engine` yang membawa salinan mesin di
  dalamnya, sehingga bisa dibagikan tanpa repo asal.
- Target `make sync-skill` dan `make check-skill-sync` untuk menjaga salinan
  mesin tetap sama dengan `src/`.

## [1.0.0] - 2026-12-04

### Added

- Paket Python yang dapat dipasang (`pip install -e .`) dengan perintah CLI
  `yt-transcript`, `python -m yt_deep_transcript`, dan shim `run.py`.
- Test suite `pytest` untuk extractor, formatter, dan CLI.
- Konfigurasi Ruff, mypy, coverage, pre-commit, dan GitHub Actions CI.
- `LICENSE` (MIT), `CONTRIBUTING.md`, `CHANGELOG.md`, `.editorconfig`,
  dan `Makefile`.
- Contoh dokumen di `samples/`.

### Changed

- Struktur kode dipindah ke `src/yt_deep_transcript/` (src layout).
- `ExtractionError` kini dilempar oleh library; CLI menangkapnya dan
  mengembalikan exit code 1 dengan pesan yang jelas.
- File sementara takarir memakai `tempfile.TemporaryDirectory`, bukan `/tmp`
  yang di-hardcode.
- Folder `outputs/` tidak lagi dilacak Git; hasil generate bersifat lokal.

### Removed

- `requirements.txt` (dependensi kini didefinisikan di `pyproject.toml`).
- Paket lama `engine/`.

## [0.1.0] - 2026-11-05

### Added

- Ekstraksi takarir YouTube via `yt-dlp` dan Node.js.
- Pembersih URL, fallback bahasa takarir, deteksi bab, dan formatter Markdown.
- Skill `youtube-deep-transcript` untuk Claude Code dan panduan `AGENTS.md`.
