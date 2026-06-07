---
title: Kantor AI
emoji: 🏢
colorFrom: blue
colorTo: indigo
sdk: docker
app_port: 7860
pinned: false
---

# 🏢 Kantor AI — Konsultan Bisnis Virtual Multi-Agent

Sistem **multi-agent** (CrewAI) yang berperan seperti satu kantor konsultan:
sekumpulan "ahli" AI yang saling berkolaborasi untuk menganalisis ide,
merekomendasikan bisnis, dan menyusun rencana operasional — dengan jujur &
tegas, **bukan sekadar "yes-man"**.

## 👥 Tim AI

| Agent | Tugas |
|-------|-------|
| 🎧 Customer Service | Menggali & memperjelas ide/aset |
| 🧩 Prompt Engineer | Mengubah ide jadi brief terstruktur |
| 📣 Marketing | Analisis pasar & positioning |
| 💰 Sales | Analisis value proposition & harga |
| 🚀 Business Development | Model bisnis & skalabilitas |
| 📊 Finance | Biaya, ROI, kelayakan, BEP |
| 👔 Project Director (CEO) | Keputusan akhir + roadmap |
| 🧑‍💼 HR & Operasional | Kebutuhan karyawan, jobdesk, SOP, KPI |

Para agent **saling terhubung**: output satu agent menjadi masukan agent
berikutnya (lihat `tasks.py` bagian `context`).

## ✨ 3 Mode

1. **Analisis Ide** — Anda punya ide → tim menilai dari berbagai sudut (SWOT)
   lalu memberi **vonis**: `KURANG BAGUS` / `SETENGAH MATANG` / `SUDAH BAGUS`.
2. **Rekomendasi dari Aset** — Anda punya aset (mis. ruko) tapi belum punya ide
   → tim mengusulkan 5 kandidat bisnis, menilai, lalu **merekomendasikan yang
   terbaik** + tabel modal, biaya, proyeksi pendapatan, BEP, daftar belanja,
   langkah 30-60-90 hari, dan **kebutuhan karyawan**.
3. **SOP & KPI** — setelah satu bisnis dipilih → tim menyusun **SOP kerja** dan
   **KPI terukur** yang siap pakai.

## 🚀 Cara Menjalankan

### 1. Virtual environment & dependencies
```bash
cd kantor-ai
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Konfigurasi (API key)
```bash
cp .env.example .env
```
Buka `.env`, pilih `MODEL`, isi API key. **Untuk uji coba GRATIS pakai Groq:**
```
MODEL=groq/llama-3.3-70b-versatile
GROQ_API_KEY=gsk_xxxxxxxx
```
Dapatkan API key gratis (tanpa kartu kredit) di <https://console.groq.com>.

> ⚠️ **Batas tier gratis Groq:** ada batas token per menit (TPM) & per hari
> (TPD, ±100rb/hari untuk model 70B). Kode sudah punya **retry otomatis** saat
> kena limit. Jika jatah harian habis, ganti sementara ke model lebih ringan
> `groq/llama-3.1-8b-instant`, atau pakai API berbayar untuk hasil terbaik.

### 3. Jalankan salah satu mode

**Mode 1 — Analisis Ide (CLI interaktif):**
```bash
python main.py
```

**Mode 1 — Web app (tampilan browser):**
```bash
python -m uvicorn app:app --port 8000
# lalu buka http://localhost:8000
```

**Mode 2 — Rekomendasi dari Aset:**
```bash
python run_rekomendasi.py "Saya punya ruko 3 lantai di Kelapa Gading..."
# hasil tersimpan di demo_output.md
```

**Mode 3 — SOP & KPI:**
```bash
python run_sop_kpi.py "Coworking space di ruko 3 lantai Kelapa Gading..."
# hasil tersimpan di sop_kpi_output.md
```

## 🔧 Ganti Provider LLM

Cukup ubah `MODEL` di `.env`, tanpa mengubah kode:

| Provider | Contoh nilai MODEL | API key | Gratis? |
|----------|--------------------|---------|---------|
| **Groq** ⭐ | `groq/llama-3.3-70b-versatile` | `GROQ_API_KEY` | ✅ |
| Groq (ringan) | `groq/llama-3.1-8b-instant` | `GROQ_API_KEY` | ✅ |
| Gemini | `gemini/gemini-2.5-flash` | `GEMINI_API_KEY` | ✅ |
| Ollama (lokal) | `ollama/llama3.1` | — | ✅ |
| OpenAI | `openai/gpt-4o-mini` | `OPENAI_API_KEY` | ❌ |
| Anthropic | `anthropic/claude-3-5-sonnet-20241022` | `ANTHROPIC_API_KEY` | ❌ |

Atur panjang jawaban maksimum lewat `.env`: `MAX_TOKENS=4000`.

## 📁 Struktur Proyek

```
kantor-ai/
├── main.py             # Mode 1: CLI interaktif
├── app.py              # Mode 1: web app (FastAPI) + streaming progress
├── static/index.html   # Tampilan web
├── run_rekomendasi.py  # Mode 2: rekomendasi dari aset
├── run_sop_kpi.py      # Mode 3: SOP & KPI
├── crew.py             # Merakit tim & alur kerja tiap mode
├── agents.py           # Definisi agent + kepribadian tegas
├── tasks.py            # Definisi semua task/alur kerja
├── llm_config.py       # Konfigurasi LLM multi-provider + retry rate limit
├── requirements.txt
├── .env.example
└── .gitignore
```

## 🧠 Kenapa Agent-nya "Tegas" (bukan yes-man)?

Kunci ada di `agents.py` pada konstanta `PRINSIP_KANTOR` yang ditanamkan ke
setiap agent: tugas mereka **melindungi pengguna dari keputusan buruk**, wajib
berpikir lewat kerangka **SWOT**, dan setiap kritik harus disertai **solusi
konkret berbasis angka**.

## 🔜 Pengembangan Selanjutnya

- Memberi agent **akses internet** untuk riset harga & kompetitor real-time.
- Menambahkan **mode 2 & 3 ke web app** (saat ini baru mode 1 di web).
- **Chat bolak-balik** agar pengguna bisa menjawab pertanyaan klarifikasi.
- Menyimpan hasil ke database & ekspor PDF.
- Beralih ke model berbayar untuk analisis yang lebih dalam & konsisten.


## 🌐 Deploy GRATIS ke Internet (Render)

Agar website bisa diakses siapa saja lewat link (termasuk dari HP), deploy
gratis ke [Render](https://render.com):

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/gagasa-best/Kantor-AI)

### Langkah (sekali saja, ~5 menit):
1. Buka <https://render.com> → **Sign up** pakai akun **GitHub** Anda.
2. Klik **New** → **Blueprint** → pilih repo **Kantor-AI** (Render otomatis
   membaca file `render.yaml`).
3. Render akan minta isi **GROQ_API_KEY** → tempel API key Groq Anda
   (yang diawali `gsk_...`). Ini rahasia & hanya tersimpan di Render.
4. Klik **Apply** / **Create** → tunggu proses build (±3-5 menit).
5. Selesai! Anda dapat link publik seperti `https://kantor-ai.onrender.com`.

> ⚠️ Catatan tier gratis Render:
> - Situs "tidur" setelah ±15 menit tidak dipakai; akses pertama setelah tidur
>   butuh ±30-60 detik untuk "bangun". Wajar untuk paket gratis.
> - Model gratis Groq punya batas token harian. Untuk situs yang dipakai banyak
>   orang, pertimbangkan API berbayar agar tidak cepat habis.
