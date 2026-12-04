# Format Dokumen Keluaran

Gunakan template ini saat menyusun hasil akhir. Urutan bagian penting agar
dokumen konsisten dan mudah dipindai.

## Template

```markdown
# Transkrip Dialog: [Judul Video]

- **Channel (Saluran)**: [Nama Saluran](URL kanal)
- **Host (Pemandu Acara)**: [Nama Host jika ada]
- **Guest (Bintang Tamu)**: [Nama Tamu jika ada]
- **Tanggal Tayang**: [tanggal]
- **Durasi**: [HH:MM:SS]
- **URL Video**: [tautan]

---

## 📑 Daftar Bab Video (Chapters)

- **[00:00]** Judul bab
- **[05:12]** Judul bab berikutnya

---

## 🧭 Panduan Membaca & Intisari Pembahasan (Executive Summary)

**Babak 1 — [Topik] (Menit 00:00 – 12:30)**
- Poin inti pertama.
- Poin inti kedua.
- Pesan/keputusan utama.

**Babak 2 — [Topik] (Menit 12:30 – 25:00)**
- ...

---

## 📚 Kamus Istilah & Konsep Penting (Glossary for Beginners)

**Istilah A**
Definisi sederhana tanpa jargon.
💡 *Analogi:* perumpamaan konkret dari kehidupan sehari-hari.

**Istilah B**
...

---

## 💬 Dialog Lengkap

**[00:00] Host:** Kalimat verbatim...

**[00:15] Guest:** Kalimat verbatim...

**[01:02] Host:** ...
```

## Aturan pengisian

1. **Metadata** — ambil dari JSON `metadata`. Jangan mengarang view count atau
   tanggal; kosongkan bila tidak tersedia.
2. **Chapters** — salin dari `metadata.chapters`. Jika kosong, hapus bagian ini.
3. **Executive Summary** — 5–8 babak kronologis, masing-masing dengan rentang
   waktu dan 2–4 poin. Hindari ringkasan yang mengulang dialog mentah.
4. **Glossary** — hanya istilah yang benar-benar muncul di video. Satu istilah
   satu blok; definisi lalu analogi.
5. **Dialog** — 100% verbatim, satu giliran per paragraf, label
   `**[timestamp] Nama:**`. Pisahkan paragraf dengan baris kosong agar mudah
   dibaca.
6. **Nama pembicara** — gunakan nama asli bila yakin; jika tidak, label netral
   (`Pembicara 1`, `Pembicara 2`) dan sebutkan keterbatasan ini di laporan akhir.

## Contoh ringkas

```markdown
## 🧭 Panduan Membaca & Intisari Pembahasan (Executive Summary)

**Babak 1 — Pembuka (Menit 00:00 – 02:00)**
- Pembicara menjelaskan alasan topik ini penting.
- Ia membedakan dua cara menilai diri: dari dalam vs dari persepsi orang lain.

## 📚 Kamus Istilah & Konsep Penting (Glossary for Beginners)

**Inner Scorecard**
Penilaian terhadap diri sendiri yang berasal dari dalam, bukan dari pujian orang lain.
💡 *Analogi:* seperti rapor yang kita tulis jujur untuk diri sendiri, bukan rapor yang dipamerkan ke tetangga.

## 💬 Dialog Lengkap

**[00:00] Host:** Halo semuanya, hari ini kita akan membahas satu konsep sederhana.
```
