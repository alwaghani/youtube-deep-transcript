# Panduan Kontribusi (Contributing)

Terima kasih sudah ingin berkontribusi. Dokumen ini menjelaskan cara menyiapkan
lingkungan, standar kode, dan alur pengajuan perubahan.

## 1. Menyiapkan Lingkungan

```bash
git clone https://github.com/alwaghani/youtube-deep-transcript.git
cd youtube-deep-transcript
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
pre-commit install
```

Prasyarat sistem: Python 3.10+, Node.js 20+, dan `yt-dlp` (terpasang otomatis
sebagai dependensi Python).

## 2. Alur Kerja

1. Buat branch dari `main` dengan nama deskriptif, misalnya
   `feat/fallback-subtitle` atau `fix/chapter-parsing`.
2. Tulis perubahan beserta test-nya.
3. Jalankan seluruh quality gate sebelum commit:

   ```bash
   make check
   ```

4. Commit memakai [Conventional Commits](https://www.conventionalcommits.org/):
   `feat: ...`, `fix: ...`, `docs: ...`, `refactor: ...`, `test: ...`,
   `chore: ...`. Contoh yang sudah dipakai di repo ini:
   `feat(engine): tambahkan deteksi bab otomatis`.
5. Buka pull request ke `main` dan jelaskan perilaku sebelum/sesudah.

## 3. Standar Kode

- Gaya kode dijaga otomatis oleh **Ruff** (lint + format) dan **mypy** (tipe).
- Semua fungsi publik wajib memiliki docstring dan type hint.
- Logika parsing harus berupa fungsi murni yang bisa diuji tanpa jaringan
  (lihat `parse_vtt`, `build_chunks`, `parse_chapters_from_description`).
- Panggilan jaringan/eksternal (`yt-dlp`) tidak boleh dipanggil langsung di test;
  gunakan `monkeypatch`.
- Pesan error untuk pengguna ditulis dalam bahasa Indonesia yang jelas, dan
  dilempar sebagai `ExtractionError` dari layer library.
- Setelah mengubah `src/yt_deep_transcript/`, jalankan `make sync-skill` agar
  salinan mesin di skill portabel ikut diperbarui. `make check` akan gagal bila
  salinan tersebut tertinggal.

## 4. Test

```bash
pytest                     # cepat
pytest --cov               # dengan coverage
pytest tests/test_cli.py -k json   # subset
```

Test baru wajib menyertai perubahan perilaku. Target coverage tidak dipatok
angka, tetapi jalur utama (parsing, chunking, formatter, CLI) harus tercakup.

## 5. Dokumentasi

- Perubahan perilaku pengguna harus memperbarui `README.md`.
- Perubahan alur kerja agen harus memperbarui `AGENTS.md` dan
  `.claude/skills/youtube-deep-transcript/SKILL.md`.
- Catat perubahan penting di `CHANGELOG.md` pada bagian `[Unreleased]`.

## 6. Melaporkan Bug

Sertakan URL video (atau video contoh serupa), versi Python, versi `yt-dlp`,
perintah yang dijalankan, dan output error lengkap. Jangan menyertakan data
pribadi.
