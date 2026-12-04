# YouTube Transcript Engine (Portable)

Skill mandiri untuk mengekstrak transkrip YouTube tanpa perlu repo asal.
Seluruh mesin Python ikut di dalam folder ini (`scripts/yt_deep_transcript/`),
jadi cukup salin folder skill ke komputer teman, lalu minta agennya menyiapkan
dependensi.

## Instalasi untuk teman

1. Salin seluruh folder `youtube-transcript-engine/` ke:
   - `~/.claude/skills/` (berlaku untuk semua proyek), atau
   - `<proyek>/.claude/skills/` (hanya proyek tersebut).
2. Minta agen membaca `SKILL.md`, lalu jalankan pemeriksaan lingkungan.
3. Jika ada dependensi yang kurang, agen mengikuti `references/setup.md`.

## Prasyarat

- Python 3.10+
- Node.js 20+
- `yt-dlp` (dipasang dari `requirements.txt`)
- `ffmpeg` tidak diperlukan untuk ekstraksi takarir

## Uji cepat

```bash
python3 scripts/run_extract.py --version
python3 scripts/run_extract.py "https://youtu.be/VIDEO_ID" --json-only
```

Semua detail alur kerja, format keluaran, dan pemecahan masalah ada di
`SKILL.md` dan `references/`.
