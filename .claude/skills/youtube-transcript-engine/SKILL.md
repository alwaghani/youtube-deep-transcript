---
name: youtube-transcript-engine
description: Mesin transkrip YouTube portabel yang mengekstrak metadata, daftar bab, dan takarir verbatim menjadi Markdown atau JSON, lalu dapat dilanjutkan menjadi transkrip berdiarisasi dengan ringkasan per babak dan kamus istilah awam. Gunakan skill ini setiap kali pengguna meminta transkripsi, ekstraksi takarir/subtitle, rangkuman video, bedah podcast atau wawancara, atau menempelkan URL YouTube dan ingin isinya dijadikan teks — termasuk permintaan seperti "transkrip video ini", "ambil caption-nya", "ringkas podcast ini", atau "jelaskan isi video ini".
---

# YouTube Transcript Engine (Portable)

Skill ini membawa mesin Python sendiri di `scripts/yt_deep_transcript/`, jadi
tidak bergantung pada instalasi paket atau repo lain. Mesin menarik metadata dan
takarir YouTube lewat `yt-dlp`, membuang takarir bergulir yang berulang, memecah
dialog per 30–60 detik, lalu menyusun dokumen Markdown.

Skill ini mendukung dua tingkat keluaran:

1. **Ekstraksi** — metadata, bab, dialog mentah bertimestamp, JSON untuk diproses.
2. **Analisis mendalam** — diarisasi pembicara, ringkasan per babak, dan kamus
   istilah awam. Bagian ini dikerjakan oleh agen setelah ekstraksi.

## Kapan dipakai

Gunakan skill ini bila pengguna ingin mengubah video YouTube menjadi teks,
meringkas podcast, mengambil caption, atau menganalisis isi video. Jangan
mengarang transkrip dari ingatan: selalu jalankan mesin lebih dulu.

## Prasyarat

- Python 3.10+
- Node.js 20+ (runtime JavaScript untuk `yt-dlp`)
- `yt-dlp` (lihat `requirements.txt`)

Jika prasyarat belum terpenuhi, baca `references/setup.md` dan ikuti langkah
instalasinya sebelum melanjutkan.

## Langkah 0 — Cek lingkungan

Tentukan dulu direktori skill ini (folder yang memuat `SKILL.md`). Semua perintah
di bawah memakai path absolut ke direktori tersebut agar tidak bergantung pada
direktori kerja saat ini.

```bash
python3 "<SKILL_DIR>/scripts/run_extract.py" --version
```

Jika perintah gagal karena Python/Node/`yt-dlp` belum ada, selesaikan
`references/setup.md` lalu ulangi. Jangan lanjut dengan asumsi.

## Langkah 1 — Ekstraksi

Pilih JSON bila hasil akan dianalisis lebih lanjut; pilih Markdown bila pengguna
hanya butuh transkrip mentah.

```bash
# JSON mentah (metadata + chunks) — disarankan sebelum analisis mendalam
python3 "<SKILL_DIR>/scripts/run_extract.py" "<YOUTUBE_URL>" \
  --json-only --out "<WORKDIR>/outputs/subs.json"

# Markdown transkrip mentah
python3 "<SKILL_DIR>/scripts/run_extract.py" "<YOUTUBE_URL>" \
  --out "<WORKDIR>/outputs/transkrip-mentah.md"
```

Opsi berguna:

| Opsi | Fungsi |
| --- | --- |
| `--lang "id,en"` | Preferensi bahasa takarir (default `id-orig,id,en`) |
| `--out PATH` | Lokasi keluaran; default `outputs/<judul>.<ext>` |
| `--json-only` | Keluarkan JSON, bukan Markdown |
| `-v` / `--verbose` | Log debug |

Baca JSON hasil ekstraksi. Setiap chunk berisi `timestamp`, `seconds`, dan
`text`. Metadata memuat `title`, `channel`, `duration_string`, `upload_date`,
`view_count`, `chapters`, dan `description`.

## Langkah 2 — Analisis mendalam

Kerjakan bagian ini bila pengguna meminta rangkuman, bedah, atau penjelasan;
lewati bila cukup transkrip mentah.

### 2a. Diarisasi pembicara

- Identifikasi host dan guest dari judul, deskripsi, atau menit pembuka.
- Format setiap giliran: `**[timestamp] Nama Pembicara:** Kalimat...`
- Pertahankan kata-kata **100% verbatim**. Jangan meringkas, memotong, atau
  memperhalus dialog di bagian transkrip.
- Jika nama tidak diketahui, pakai label netral (`Pembicara 1`, `Pembicara 2`)
  dan jangan mengarang identitas.
- Untuk video > 25 menit atau > 50 chunk, pecah per 20–30 menit, proses paralel
  dengan subagent bila tersedia, lalu gabungkan. Pastikan tidak ada chunk yang
  hilang atau terduplikasi.

### 2b. Ringkasan per babak (Executive Summary)

Bagi percakapan menjadi 5–8 babak kronologis. Setiap babak memuat:

- rentang waktu (`Menit XX:XX – YY:YY`),
- poin inti/argumen yang dibahas,
- kesimpulan atau pesan moral pembicara.

### 2c. Kamus istilah awam (Glossary)

Kumpulkan istilah teknis, singkatan, nama teori, atau referensi budaya/sejarah
yang muncul. Untuk setiap istilah beri definisi sederhana dan satu analogi
sehari-hari yang konkret. Contoh gaya:

> **Compounding (efek bergulir)** — hasil yang tumbuh karena hasil sebelumnya
> ikut menghasilkan lagi.
> 💡 *Analogi:* bola salju yang menggelinding menuruni bukit; makin lama makin
> besar.

## Langkah 3 — Susun dan simpan

Gabungkan metadata, ringkasan, glossary, dan dialog. Simpan ke
`outputs/transkrip-<slug>.md` di direktori kerja pengguna (bukan di dalam folder
skill). Gunakan template lengkap di `references/output-format.md`.

Setelah selesai:

1. Laporkan path file hasil.
2. Sebutkan durasi, jumlah segmen, dan bahasa takarir yang dipakai.
3. Beri tahu bila ada bagian yang tidak yakin (misalnya nama pembicara).

## Aturan kualitas

- **Verbatim**: dialog tidak boleh diringkas atau diubah kata-katanya.
- **Timestamp**: setiap giliran dialog punya penanda waktu dari mesin.
- **Jangan mengarang**: jika takarir tidak tersedia atau nama pembicara tidak
  diketahui, katakan demikian.
- **Privasi**: jangan mengunggah transkrip ke layanan eksternal atau meng-commit
  hasil berisi data pribadi tanpa izin pengguna.
- **Hak cipta**: ingatkan pengguna bahwa konten video tetap milik pembuatnya.

## Pemecahan masalah

| Gejala | Penyebab umum | Tindakan |
| --- | --- | --- |
| `'yt-dlp' tidak ditemukan di PATH` | Belum dipasang | Ikuti `references/setup.md` |
| `'node' tidak ditemukan di PATH` | Node.js belum ada | Pasang Node.js 20+ |
| `Tidak ada takarir yang tersedia` | Video tanpa CC | Coba bahasa lain; jika tetap gagal, laporkan ke pengguna |
| `HTTP 429` / diblokir | Rate limit YouTube | Tunggu, coba lagi, atau pakai `--lang` takarir manual |
| `Output metadata yt-dlp bukan JSON` | yt-dlp gagal/versi lama | Perbarui `yt-dlp` |
| `pip` menolak instalasi | PEP 668 (externally managed) | Buat venv, lihat `references/setup.md` |
| Video sangat panjang | Waktu proses lama | Ekstraksi tetap cepat; pecah analisis per 20–30 menit |

## Referensi

- `references/setup.md` — instalasi Python, Node.js, yt-dlp, venv, dan verifikasi.
- `references/output-format.md` — template dokumen dan contoh keluaran.
- `requirements.txt` — dependensi Python minimal.
