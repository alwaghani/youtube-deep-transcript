# AGENTS.md

Panduan ini ditujukan untuk **semua AI coding assistant & agent** (Claude Code,
Cursor, Windsurf, Codex, Roo Code, Aider, Copilot, dsb.) saat bekerja di
repositori ini.

---

## 📌 Ringkasan Repositori

Repositori ini mengekstrak takarir YouTube lalu menyusunnya menjadi dokumen
Markdown yang ramah orang awam. Empat kemampuan intinya:

1. **Ekstraksi takarir** via `yt-dlp` tanpa mengunduh video.
2. **Pemisahan pembicara** (*speaker diarization*) secara verbatim.
3. **Ringkasan kronologis** per babak waktu.
4. **Kamus istilah awam** dengan analogi sehari-hari.

## 🗂️ Peta Kode

| Path | Isi |
| --- | --- |
| `src/yt_deep_transcript/extractor.py` | `yt-dlp`, parsing VTT, chunking, metadata |
| `src/yt_deep_transcript/formatter.py` | Penyusun dokumen Markdown |
| `src/yt_deep_transcript/cli.py` | CLI `yt-transcript` |
| `src/yt_deep_transcript/exceptions.py` | `ExtractionError`, `TranscriptError` |
| `tests/` | pytest untuk extractor, formatter, CLI |
| `samples/` | Contoh keluaran |
| `.claude/skills/youtube-deep-transcript/` | Skill Claude Code |

## 🛠️ Perintah Inti

```bash
# Ekstraksi Markdown
yt-transcript "<YOUTUBE_URL>"

# JSON mentah untuk diproses agen
yt-transcript "<YOUTUBE_URL>" --json-only

# Bahasa dan path kustom
yt-transcript "<YOUTUBE_URL>" --lang "id,en" --out "outputs/custom.md"

# Kompatibilitas tanpa instalasi
python3 run.py "<YOUTUBE_URL>"
```

Quality gate sebelum menyelesaikan perubahan:

```bash
make check   # ruff + mypy + pytest
```

## 🤖 Alur Kerja Agen

### Langkah 1 — Ekstraksi Data Mentah

```bash
yt-transcript "<YOUTUBE_URL>" --json-only
```

JSON berisi `metadata` dan `chunks` bertimestamp. Pada Claude Code, script
skill berikut setara:

```bash
python3 .claude/skills/youtube-deep-transcript/scripts/extract_youtube_subs.py \
  "<YOUTUBE_URL>" "/tmp/subs_extracted.json"
```

### Langkah 2 — Pemisahan Pembicara

- Identifikasi host dan guest dari judul, deskripsi, atau menit pembuka.
- Format wajib: `**[timestamp] Nama Pembicara:** Kalimat...`
- **Aturan ketat:** pertahankan kata-kata 100% verbatim. Jangan meringkas,
  memotong, atau memperhalus dialog.
- Video > 25 menit atau > 50 chunk: pecah per 20–30 menit dan proses paralel
  dengan subagent, lalu gabungkan.

### Langkah 3 — Ringkasan Kronologis

Bagi menjadi 5–8 babak. Setiap babak memuat rentang waktu
(`Menit XX:XX – YY:YY`), poin inti, dan pesan moral/pandangan pembicara.

### Langkah 4 — Kamus Istilah Awam

Kumpulkan istilah teknis, singkatan, dan referensi budaya/sejarah. Untuk setiap
istilah: definisi sederhana + `💡 Analogi` konkret dari kehidupan sehari-hari.

### Langkah 5 — Susun & Simpan

Simpan ke `outputs/transkrip-[nama-video].md` (folder ini di-gitignore).
Struktur dokumen:

```markdown
# Transkrip Dialog: [Judul Video]

- **Channel (Saluran)**: [Nama Saluran]
- **Host (Pemandu Acara)**: [Nama Host]
- **Guest (Bintang Tamu)**: [Nama Bintang Tamu]
- **Durasi**: [HH:MM:SS]
- **URL Video**: [Tautan YouTube]

---

## 🧭 Panduan Membaca & Intisari Pembahasan (Executive Summary)
[Babak waktu dan poin penting...]

---

## 📚 Kamus Istilah & Konsep Penting (Glossary for Beginners)
[Istilah + definisi + analogi...]

---

## 💬 Dialog Lengkap
**[00:00] Pembicara A:** ...
**[00:15] Pembicara B:** ...
```

## ✅ Aturan Pengembangan

- Jangan mengubah perilaku publik tanpa memperbarui test dan `CHANGELOG.md`.
- Logika parsing harus tetap berupa fungsi murni dan dapat diuji tanpa jaringan.
- Jangan memanggil `yt-dlp` langsung di test; gunakan `monkeypatch`.
- Ikuti gaya Ruff dan mypy strict (`make check`).
- Dokumentasi pengguna diperbarui di `README.md`; panduan agen di file ini dan
  `SKILL.md`.
