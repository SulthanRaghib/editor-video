# 🎬 AI Video Editor Workspace (`ghost-editor` + Code Lyric 9:16)

<p align="center">
  <strong>Workspace produksi video vertikal (<code>9:16</code>) berbasis AI untuk TikTok, Instagram Reels, dan YouTube Shorts — lengkap dengan skill, preset, aturan B-roll, serta resep animasi kustom <em>Code Lyric 3D IDE</em> yang langsung siap pakai setelah di-clone.</strong>
</p>

---

## ✨ Fitur Utama

- 🤖 **Agent-Ready Workspace (`.agents/skills/ghost-editor`)**
  Seluruh skill, memori resep, desain token, dan konfigurasi aturan sudah tertanam di dalam folder proyek. Saat repositori di-clone ke perangkat baru, AI agent langsung mengenali seluruh gaya dan workflow tanpa perlu mempelajari ulang dari nol.
- 💻 **Resep Kustom `Code Lyric v2` (`60 fps` / `120 fps` — Mode `lyrics` & `story`)**
  Mendukung **2 mode** super mulus hingga **`120 fps`** (H.264 High@5.2): mode **`lyrics`** (editor kode 3D gelap `JetBrains Mono` 74 px, *glowing caret*, refleksi kaca baris aktif, *wavy underline*, *badge*, dan popup *IntelliSense*) serta mode **`story`** (menggabungkan blok kode + transisi sabetan diagonal dengan 12 animasi visual makna lagu: `title_card`, `chat_bubble`, `doc_petals`, `music_card`, `calendar_grid`, `widget_grid`, `stickman_scene`, `notes_editor`, `lockscreen`, `atom_cosmos`, `crowded_lonely`, dan `light_path`).
- ✂️ **Auto-Clipper & Reframing `9:16`**
  Mendukung pemotongan klip dari tautan YouTube (`yt-dlp`) maupun file lokal, lengkap dengan pelacakan wajah (`face_track.py`), transkripsi kata-demi-kata (`transcribe.py` / Whisper), serta pemotongan *silence* otomatis.
- 🎨 **19 Resep Tata Letak & 8 Preset Gaya**
  Tersedia berbagai gaya visual siap pakai seperti **Code Lyric**, **Clean OS**, **Seoul List**, **Caption News**, **Vector Explainer**, **Kinetic Doc**, **Whiteboard**, **Stan Style**, **POV Montage**, dan lainnya.
- 🎥 **Rendering Deterministik Berbasis HyperFrames + GSAP**
  Timeline animasi ditulis menggunakan pola `track()` *seek-safe* (`fromTo` / `set`) agar setiap worker paralel merender frame yang identik tanpa artefak hitam atau ketidaksinkronan.
- 🛡️ **Kurasi B-Roll & Quality Assurance (QA) Otomatis**
  Mendukung pengecekan aturan objek/watermark (`people-rules.json`), inspeksi visibilitas/kontras teks dengan Tesseract OCR (`broll_qa.py`), audit loudness audio & sinkronisasi A/V (`render_report.py`), serta validasi frame (`hf.sh lint` & `hf.sh snapshot`).
- 💾 **Manajemen Penyimpanan Ramah SSD**
  Direktori cache sementara, virtual environment, model AI, dan file render berukuran besar diisolasi ke dalam workspace (`.cache/`, `.venvs/`, `.tools/`, `result/`) serta dikecualikan dari Git melalui `.gitignore`.

---

## 🧠 Alur Kerja Pipeline

```mermaid
flowchart LR
    A["🎵 Audio / Video / URL"] --> B["📝 Transcribe (Whisper words.json)"]
    B --> C["🧩 Pilih Recipe & Style (Code Lyric / Clean OS / Seoul List)"]
    C --> D["🎬 Build Komposisi HTML (codelyric.py / build.mjs)"]
    D --> E["🔍 Lint & Visual Snapshot (hf.sh lint & snapshot)"]
    E --> F["🎞️ Render Master 1080x1920 30fps (finals.py)"]
    F --> G["✅ QA & Output di result/"]
```

---

## 🛠️ Teknologi yang Digunakan

| Kategori | Teknologi / Tool | Peran dalam Sistem |
| :--- | :--- | :--- |
| **Orkestrasi & CLI** | Python 3.11+, PowerShell, Git Bash | Skrip build komposisi, otomasi pipeline, serta manajemen render & QA. |
| **Renderer Video** | [HyperFrames](https://github.com/heygen-com/hyperframes) (`0.8.159`), Node.js, GSAP | Merender komposisi HTML/CSS/SVG/GSAP ke video `1080x1920 @ 30 fps`. |
| **Transkripsi & Audio** | OpenAI Whisper (`openai-whisper`), FFmpeg (`Gyan.FFmpeg`) | Ekstraksi stempel waktu per kata (*word-level timestamps*) dan encoding H.264/AAC `yuv420p` BT.709. |
| **Visi & Kurasi AI** | Google Gemini API (`google-genai`), OpenCV, Pillow, NumPy | Kurasi B-roll, analisis referensi gaya, pemeriksaan aturan visual, dan tracking wajah. |
| **Caption & OCR QA** | Tesseract OCR (`ind.traineddata`), `libass` | Verifikasi ukuran, posisi, dan keterbacaan teks pada hasil render vertikal. |
| **Akuisisi Media** | `yt-dlp` | Mengunduh video atau audio referensi beserta metadata dari YouTube/TikTok. |
| **Ekstra Opsional** | `uv`, BiRefNet Matte, Film LUTs, AudioQA VAD | Cut-out subjek, pewarnaan film (*grain/print LUT*), dan deteksi jeda suara pada audio bising. |

---

## 📋 Prasyarat Instalasi

Pastikan perangkat Anda (direkomendasikan Windows 10/11 dengan Git Bash, atau macOS) sudah memiliki dependensi dasar berikut:

1. **Git & Git Bash** — diperlukan untuk menjalankan skrip shell (`hf.sh`, `doctor.sh`, `setup_*.sh`).
2. **Python 3.11 atau 3.12** — pastikan perintah `python` aktif di PATH dan set `PYTHONUTF8=1`.
3. **Node.js 18+ LTS** — diperlukan oleh `npx` untuk menjalankan `hyperframes`.
4. **FFmpeg (Full Build)** — wajib menyertakan `libx264`, `libvpx`, dan `libass` (`winget install Gyan.FFmpeg` di Windows atau `brew install ffmpeg` di macOS).
5. **Tesseract OCR** *(opsional, untuk QA caption)* — pasang via `winget install UB-Mannheim.TesseractOCR` dan tambahkan `ind.traineddata` ke folder `tessdata` (`GHOST_TESSDATA`).
6. **Gemini API Key** — dibutuhkan untuk fitur AI Vision, B-roll check, dan studi referensi (dapatkan di Google AI Studio).

---

## 🚀 Instalasi Cepat Setelah Clone

Repositori ini dirancang agar **langsung dikenali oleh AI agent** begitu selesai di-clone.

### 1. Clone Repositori
```bash
git clone <URL_REPOSITORI_ANDA> editor-video
cd editor-video
```

### 2. Jalankan Skrip Setup (`Windows PowerShell`)
Skrip [`setup.ps1`](setup.ps1) otomatis menyiapkan folder `.cache/`, `.env`, menginstal paket Python inti, dan memulihkan aset SFX/musik CC0 serta emoji:

```powershell
# Setup inti (dependensi Python + pulihkan aset library SFX/musik/emoji)
.\setup.ps1

# Atau sertakan paket opsional (Film LUTs, Captions, BiRefNet Matte, AudioQA)
.\setup.ps1 -WithOptionalVenvs
```

### 3. Konfigurasi API Key
Buka file `.agents\skills\ghost-editor\.env` yang dibuat otomatis dari [`.env.example`](.agents/skills/ghost-editor/.env.example), lalu isi API key Anda:

```env
GEMINI_API_KEY=masukkan_api_key_gemini_anda_disini
```

### 4. Verifikasi Kesehatan Environment
Jalankan pemeriksaan lewat **Git Bash**:

```bash
bash .agents/skills/ghost-editor/scripts/doctor.sh
```

Pastikan status berakhir dengan **`0 missing`** (baris bertanda `opt` bersifat opsional).

---

## 📁 Susunan Project

```text
editor-video/
├── 📄 README.md                          # Dokumentasi utama repositori GitHub
├── 📄 .gitignore                         # Mengecualikan .env, cache, venv, binary tools & hasil render berat
├── ⚙️ setup.ps1                          # Skrip bootstrap environment Windows pasca-clone
│
├── 🤖 .agents/skills/ghost-editor/       # Core AI Skill (otomatis terbaca oleh Antigravity/Agent)
│   ├── 📘 SKILL.md                       # Panduan & alur pipeline utama bagi AI agent
│   ├── 🔐 .env.example                   # Template environment variable (salin menjadi .env)
│   ├── 🚫 people-rules.json              # Aturan kurasi B-roll aktif (contoh: bebas watermark)
│   ├── 🎨 taste.json                     # Profil preferensi visual & estetika proyek
│   │
│   ├── 🧩 recipes/                       # 19 arsitektur layout/komposisi (termasuk resep kustom)
│   │   ├── 💻 code-lyric/                # Resep 60fps 3D IDE Kinetic + Animasi Makna Lagu
│   │   │   ├── codelyric.py              # Engine builder HTML/GSAP seek-safe 60fps & CLI JSON
│   │   │   ├── story_scenes.py           # Modul 9 adegan visual makna lagu (stickman, chat, kalender, dll.)
│   │   │   ├── house.json                # Design token (palet IDE gelap, font, kamera 3D, motion 60fps)
│   │   │   ├── README.md                 # Panduan alur penggunaan Code Lyric (mode lyrics & story)
│   │   │   ├── SYSTEM.md                 # Invarian arsitektur, mode, & skema scenes[]
│   │   │   └── example/                  # Contoh demo_spec.json (lyrics) & demo_story_spec.json (story)
│   │   ├── 📰 caption-news/              # Format berita dengan kartu judul & sorotan teks
│   │   ├── 📱 clean-os/                  # Gaya UI bersih & minimalis
│   │   ├── 📝 seoul-list/                # Format daftar/editorial estetik berpusat pada B-roll
│   │   ├── 📊 data-story/                # Visualisasi angka & narasi data
│   │   └── ... (explainer-vector, kinetic-doc, hologram-hud, whiteboard, dll.)
│   │
│   ├── 🎭 styles/                        # 8 preset gaya siap pakai (termasuk code-lyric.json)
│   ├── 📚 references/                    # Dokumentasi aturan gaya & template prompt studi referensi
│   ├── 🔤 templates/                     # Font lokal (JetBrains Mono, Playfair Display, dll.) & preset caption
│   ├── 📦 library/                       # Manifest SFX, LUT film, meme, dan aset audio CC0
│   └── 🔧 scripts/                       # 70+ modul Python & Bash
│       ├── transcribe.py                 # Ekstraksi transkrip & stempel waktu per kata (Whisper)
│       ├── finals.py                     # Preview, render H.264/AAC 1080x1920, no-music & QA
│       ├── hf.sh                         # Wrapper HyperFrames CLI (lint, snapshot, render)
│       ├── broll_qa.py & render_report.py# Pemeriksaan OCR caption, sinkronisasi A/V & frame hitam
│       ├── face_track.py & autocut.py    # Deteksi wajah 9:16 & pemotongan jeda diam
│       └── library_restore.py            # Pengunduh otomatis aset SFX/musik CC0 & emoji
│
├── 🎬 projects/                          # Menyimpan spec.json, reel.json & words.json ringan per proyek
│   ├── code-lyric-suatu-saat/            # Contoh proyek Code Lyric mode lyrics (lagu Indonesia)
│   ├── code-lyric-merry-christmas/       # Contoh proyek Code Lyric v2 60fps mode story
│   ├── code-lyric-iqro/                  # Contoh proyek Code Lyric v2 120fps mode story + kosmik/cahaya
│   ├── ref-tiktok-7713132142271696148/   # Hasil studi transkrip video referensi TikTok (@dimsfhmii)
│   ├── yt-6QyRGE6Cg8E/                   # Konfigurasi klip vertikal YouTube #1
│   ├── yt-qMEZ8CvjK3I/                   # Konfigurasi multi-klip vertikal YouTube #2 (3 klip)
│   └── yt-a1vF5eRVlJQ/                   # Konfigurasi multi-klip vertikal YouTube #3 (3 klip)
│
└── 📤 result/                            # Folder keluaran video final (.mp4 di-ignore dari Git)
```

---

## 🧩 Penjelasan Modul & Tampilan Utama

### 1. Modul **`Code Lyric`** (`.agents/skills/ghost-editor/recipes/code-lyric/`)
Dirancang khusus untuk konten musik, puisi kode, atau kutipan motivasi bernuansa programmer:
- **`codelyric.py`**: Membaca `spec.json` atau dipanggil melalui API Python (`CodeLyric`), lalu membangun komposisi HTML HyperFrames dengan:
  - Pengetikan per karakter tersinkronisasi ke `words.json` (`timed_parts`) dengan *glowing caret* (`|`).
  - Efek **mirror glass reflection** (`scaleY(-1)` + fade mask) tepat di bawah baris aktif serta *depth-of-field* meredupkan baris terdahulu.
  - Pergerakan **kamera perspektif 3D** (`perspective: 920px`) yang mengikuti kursor serta fitur `pullback` otomatis yang menjaga blok kode tetap terpusat di kanvas `1080x1920`.
  - Elemen mikro IDE: *wavy red underline* (`wavy`), inline `badge`, kotak seleksi (`select_token`), dan popup *IntelliSense autocomplete* (`popups`) yang otomatis menempel di bawah kursor aktif.
- **`house.json`**: Menyimpan konstanta visual terstandarisasi (warna `#06080C`, palet sintaks `kw/fn/var/type/err/op/punct`, font `JetBrains Mono` `74 px`, sudut kamera 3D, serta profil suara ketikan/whoosh).

### 2. Modul **Auto-Render & QA** (`scripts/finals.py`, `scripts/hf.sh`, `scripts/broll_qa.py`)
- **`hf.sh lint` & `hf.sh snapshot`**: Memvalidasi tidak adanya kesalahan komposisi/timeline dan mengambil *screenshot* di detik tertentu sebelum render penuh.
- **`finals.py`**: Menghasilkan preview berkecepatan tinggi (`720x1280`), master pengiriman siap unggah (`1080x1920`, `30 fps CFR`, H.264 High@4.2, `BT.709`, audio AAC `256 kbps 48 kHz`), dan laporan QA lengkap.

---

## 💡 Contoh Penggunaan

### Cara A — Menggunakan AI Agent Langsung (Direkomendasikan)
Cukup beri instruksi bahasa alami di chat AI pada workspace ini:

> *"Buatkan video 9:16 pakai gaya **Code Lyric** dari audio ini, gunakan bahasa Indonesia dan simpan hasilnya ke `result/`."*

> *"Ambil 3 klip paling menarik dari `https://www.youtube.com/watch?v=...` dengan rasio 9:16 tanpa teks bahasa Inggris/Rusia, lalu buatkan caption dan 5 hashtag."*

### Cara B — Menggunakan CLI Secara Manual

#### 1️⃣ Membuat Video `Code Lyric` dari `spec.json`
```powershell
# 1. Ekstrak stempel waktu per kata dari audio/lagu
python .agents\skills\ghost-editor\scripts\transcribe.py projects\proyek-baru\audio.mp3 --out projects\proyek-baru\words.json --lang id --model small

# 2. Bangun komposisi HTML dari spesifikasi kode/lirik
python .agents\skills\ghost-editor\recipes\code-lyric\codelyric.py --spec projects\proyek-baru\spec.json --out projects\proyek-baru

# 3. Validasi komposisi & ambil snapshot pratinjau (jalankan di Git Bash)
bash .agents/skills/ghost-editor/scripts/hf.sh lint projects/proyek-baru
bash .agents/skills/ghost-editor/scripts/hf.sh snapshot projects/proyek-baru --at 1.8,8.5,20.1,30.8 --no-end --describe false

# 4. Render final 1080x1920 (9:16) ke folder result/
python .agents\skills\ghost-editor\scripts\finals.py render projects\proyek-baru --out result --style "Code Lyric" --code "R01" --title "Judul Video" --force --no-nomusic
```

#### 2️⃣ Menguji Template Bawaan `Code Lyric`
```powershell
python .agents\skills\ghost-editor\recipes\code-lyric\codelyric.py `
  --spec .agents\skills\ghost-editor\recipes\code-lyric\example\demo_spec.json `
  --out projects\test-codelyric
```

---

## 🔒 Keamanan & Kebijakan Git (`.gitignore`)

File berikut **sengaja tidak diikutsertakan ke GitHub** demi keamanan API key serta menjaga ukuran repositori tetap ringan dan cepat di-clone:
- Kredensial sensitif: `.env` dan `**/.env` (gunakan `.env.example` sebagai acuan).
- Cache, venv & tools lokal: `.cache/`, `.python/`, `.tools/`, `.venvs/`, `node_modules/`, `__pycache__/`.
- Hasil render & aset media mentah berukuran besar: `result/*.mp4`, `projects/**/*.mp4`, `projects/**/*.mp3`, `.hyperframes/`, `library/music/*.mp3`, `library/luts/*.cube`, `library/models/*.onnx`.
