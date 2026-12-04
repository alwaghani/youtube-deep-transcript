# 🎙️ YouTube Deep Transcript & Layman Explainer

[![CI](https://github.com/alwaghani/youtube-deep-transcript/actions/workflows/ci.yml/badge.svg)](https://github.com/alwaghani/youtube-deep-transcript/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)

Mesin otomatis untuk mengekstrak, membersihkan, dan menganalisis video YouTube
(podcast, wawancara, kuliah) menjadi dokumen transkrip Markdown yang ramah orang
awam: dialog verbatim, ringkasan per babak waktu, dan kamus istilah dengan
analogi sehari-hari.

## ✨ Fitur

- **Ekstraksi cepat & ringan** — hanya mengunduh takarir via `yt-dlp`, bukan video.
- **Pembersih URL** — mendukung `youtu.be`, Shorts, embed, mobile, dan ID video;
  parameter pelacak seperti `?si=` dibuang.
- **Pembersihan teks** — membuang tag HTML dan takarir bergulir yang berulang.
- **Fallback takarir cerdas** — beralih ke takarir manual/`*-orig` bila bahasa
  utama tidak tersedia, mengurangi risiko HTTP 429.
- **Deteksi bab** — membaca chapter resmi YouTube atau timestamp di deskripsi.
- **Diarisasi pembicara** — memisahkan penutur dengan label
  `**[timestamp] Nama:**` tanpa mengubah kata asli.
- **Ringkasan eksekutif** — peta pembahasan per babak waktu.
- **Kamus istilah awam** — jargon dijelaskan dengan analogi sehari-hari.

## 📁 Struktur Repositori

```text
transcript/
├── src/yt_deep_transcript/          # Paket Python (src layout)
│   ├── __init__.py
│   ├── __main__.py                  # python -m yt_deep_transcript
│   ├── cli.py                       # CLI + sanitasi nama file
│   ├── extractor.py                 # yt-dlp, parsing VTT, chunking
│   ├── formatter.py                 # penyusun dokumen Markdown
│   ├── exceptions.py                # ExtractionError, TranscriptError
│   └── py.typed
├── tests/                           # pytest: extractor, formatter, CLI
├── samples/                         # contoh dokumen keluaran
├── .claude/skills/                  # skill Claude Code
│   ├── youtube-deep-transcript/     # alur analisis mendalam
│   └── youtube-transcript-engine/   # skill portabel + mesin tersemat
├── .github/workflows/ci.yml         # GitHub Actions
├── pyproject.toml                   # metadata, dependensi, konfigurasi tool
├── Makefile                         # perintah pengembangan
├── run.py                           # shim kompatibilitas `python3 run.py`
├── AGENTS.md                        # panduan agen AI lintas platform
├── CONTRIBUTING.md
└── CHANGELOG.md
```

Folder `outputs/` bersifat lokal dan **tidak dilacak Git**. Hasil generate
disimpan di sana; contoh format ada di [`samples/`](samples/).

## ⚙️ Prasyarat

- **Python** 3.10+
- **Node.js** 20+ (untuk runtime JavaScript `yt-dlp`)
- **yt-dlp** — terpasang otomatis sebagai dependensi Python
- **ffmpeg** — opsional; tidak diperlukan untuk ekstraksi takarir

## 🚀 Instalasi

```bash
git clone https://github.com/alwaghani/youtube-deep-transcript.git
cd youtube-deep-transcript

python3 -m venv .venv
source .venv/bin/activate

pip install -e ".[dev]"      # instal paket + tooling pengembangan
pre-commit install           # pasang git hook (opsional tapi disarankan)
```

Untuk pemakaian biasa tanpa tooling pengembangan:

```bash
pip install .
```

## 🧑‍💻 Cara Penggunaan

### 1. Lewat AI Agent (rekomendasi)

Repositori ini **agent-agnostic**: kompatibel dengan Claude Code, Cursor,
Windsurf, Codex, Roo Code, Aider, dan lainnya. Buka repo ini di AI assistant
pilihanmu, lalu minta:

```text
Tolong bedah dan transkrip video ini: https://youtu.be/LINK_VIDEO
```

Agen akan membaca `AGENTS.md` (atau `.claude/skills/` untuk Claude Code) dan
menghasilkan dokumen lengkap di `outputs/`.

### 1b. Skill portabel untuk dibagikan

Folder `.claude/skills/youtube-transcript-engine/` adalah skill **mandiri**:
seluruh mesin Python tersemat di dalamnya (`scripts/yt_deep_transcript/`),
sehingga bisa di-zip dan dibagikan tanpa menyertakan repo ini.

```bash
# Salin ke skill global atau skill proyek teman:
cp -r .claude/skills/youtube-transcript-engine ~/.claude/skills/
```

Penerima cukup meminta agennya membaca `SKILL.md`; panduan instalasi
(Python, Node.js, `yt-dlp`) ada di `references/setup.md`. Setelah mengubah kode
engine, jalankan `make sync-skill` agar salinan tersemat ikut diperbarui —
CI akan gagal bila keduanya berbeda.

### 2. Lewat CLI

```bash
# Markdown lengkap (metadata + dialog mentah)
yt-transcript "https://youtu.be/LINK_VIDEO"

# JSON mentah untuk diproses agen/skrip lain
yt-transcript "https://youtu.be/LINK_VIDEO" --json-only

# Pilih bahasa takarir dan lokasi keluaran
yt-transcript "https://youtu.be/LINK_VIDEO" --lang "id,en" --out outputs/custom.md

# Alternatif tanpa entry point
python3 -m yt_deep_transcript "https://youtu.be/LINK_VIDEO"
python3 run.py "https://youtu.be/LINK_VIDEO"   # kompatibel dengan cara lama
```

Opsi CLI:

| Opsi | Keterangan |
| --- | --- |
| `--lang` | Kode bahasa takarir, dipisah koma (default `id-orig,id,en`) |
| `--out` | Path keluaran; default `outputs/<judul>.md` atau `.json` |
| `--json-only` | Tulis JSON mentah, bukan Markdown |
| `-v`, `--verbose` | Aktifkan log debug |
| `--version` | Tampilkan versi |

Exit code: `0` sukses, `1` gagal ekstraksi atau gagal menulis file.

## 🛠️ Pengembangan

```bash
make install-dev   # venv + editable install + pre-commit
make test          # pytest + coverage
make lint          # ruff check + ruff format --check
make format        # auto-fix + format
make typecheck     # mypy (strict, src/)
make check         # lint + typecheck + test
make build         # sdist + wheel
```

Quality gate yang sama dijalankan di GitHub Actions untuk Python 3.10–3.14.

Panduan kontribusi lengkap ada di [`CONTRIBUTING.md`](CONTRIBUTING.md).

## 🧩 Cara Kerja Singkat

1. `extractor.py` menjalankan `yt-dlp -j` untuk metadata, lalu mengunduh VTT
   (`--skip-download`).
2. `parse_vtt()` membersihkan tag dan membuang cue berulang.
3. `build_chunks()` mengelompokkan dialog per 30–60 detik.
4. `formatter.py` menyusun metadata, bab, ringkasan, glossary, dan dialog.
5. Untuk analisis mendalam, skill/agen AI menambahkan diarisasi pembicara,
   ringkasan per babak, dan glossary dengan analogi.

## ⚖️ Lisensi

Dirilis di bawah [MIT License](LICENSE).

> Konten video tetap milik pemiliknya. Gunakan alat ini secara bertanggung jawab
> dan patuhi ketentuan layanan YouTube serta hak cipta.
