# Setup Lingkungan

Panduan ini dipakai agen ketika `scripts/run_extract.py` gagal karena
dependensi belum tersedia. Jalankan perintah pemeriksaan lebih dulu, lalu
instal hanya yang kurang.

## 1. Periksa versi

```bash
python3 --version    # butuh 3.10+
node --version       # butuh 20+
yt-dlp --version     # butuh versi terbaru
```

Jika `yt-dlp` belum ada tetapi Python ada, mesin tetap bisa dipasang lewat pip
(langkah 3).

## 2. Pasang Node.js

`yt-dlp` memakai Node.js untuk melewati tantangan JavaScript YouTube.

- **Fedora/RHEL:** `sudo dnf install nodejs`
- **Debian/Ubuntu:** `sudo apt install nodejs npm`
- **macOS (Homebrew):** `brew install node`
- **Windows:** unduh installer LTS dari <https://nodejs.org/>
- **Tanpa root:** gunakan `nvm` (<https://github.com/nvm-sh/nvm>) lalu
  `nvm install 20`.

Verifikasi dengan `node --version`.

## 3. Pasang yt-dlp

Cara yang disarankan adalah venv agar tidak bentrok dengan paket sistem:

```bash
python3 -m venv "<SKILL_DIR>/.venv"
"<SKILL_DIR>/.venv/bin/python" -m pip install --upgrade pip
"<SKILL_DIR>/.venv/bin/python" -m pip install -r "<SKILL_DIR>/requirements.txt"
```

Di Windows, path venv adalah `<SKILL_DIR>\.venv\Scripts\python.exe`.

Jika venv tidak diinginkan dan sistem mengizinkan:

```bash
python3 -m pip install --user -r "<SKILL_DIR>/requirements.txt"
```

Jika muncul error PEP 668 (`externally-managed-environment`), jangan paksa
dengan `--break-system-packages`; gunakan venv di atas.

Saat memakai venv, jalankan mesin dengan Python venv:

```bash
"<SKILL_DIR>/.venv/bin/python" "<SKILL_DIR>/scripts/run_extract.py" --version
```

## 4. Verifikasi

```bash
python3 "<SKILL_DIR>/scripts/run_extract.py" --version
```

Keluaran yang diharapkan: `yt-transcript 1.0.0`.

Uji ekstraksi singkat:

```bash
python3 "<SKILL_DIR>/scripts/run_extract.py" "https://youtu.be/e97qxIPEmYY" \
  --json-only --out "/tmp/uji-transkrip.json"
```

Jika berhasil, file JSON akan berisi `metadata` dan `chunks`.

## 5. Memperbarui yt-dlp

YouTube sering mengubah proteksinya. Jika ekstraksi tiba-tiba gagal:

```bash
python3 -m pip install --upgrade yt-dlp
# atau, bila memakai venv:
"<SKILL_DIR>/.venv/bin/python" -m pip install --upgrade yt-dlp
```

## 6. Memindahkan skill ke komputer lain

Skill ini mandiri; tidak perlu repo asal.

1. Salin seluruh folder `youtube-transcript-engine/`.
2. Letakkan di `~/.claude/skills/` (semua proyek) atau
   `<proyek>/.claude/skills/` (satu proyek).
3. Minta agen membaca `SKILL.md`; agen akan menjalankan pemeriksaan di atas.
4. Jangan sertakan folder `.venv/` saat membagikan; biarkan penerima membuat
   venv sendiri agar sesuai sistemnya.

## 7. Catatan platform

- **Windows:** gunakan `py -3` bila `python3` tidak dikenali.
- **Tanpa akses internet:** skill tidak bisa menarik takarir; minta file VTT
  secara manual, lalu hubungi pemilik skill untuk jalur offline.
- **ffmpeg:** tidak diperlukan untuk ekstraksi takarir karena video tidak
  diunduh.
