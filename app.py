"""
app.py
======
Backend web (FastAPI) untuk Kantor AI.

Menyediakan:
  GET  /              -> halaman web (frontend)
  GET  /api/health    -> cek apakah API key sudah diatur
  POST /api/analyze   -> menjalankan tim AI & MENGALIRKAN (stream) hasil
                         tiap agent satu per satu (format NDJSON), supaya
                         frontend bisa menampilkan progress secara live.

Cara menjalankan:
    .venv/bin/python -m uvicorn app:app --reload --port 8000
lalu buka http://localhost:8000
"""

import json
import os
import queue
import threading

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.responses import StreamingResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from crew import bangun_kantor

load_dotenv()

app = FastAPI(title="Kantor AI", version="1.0.0")

# Folder berisi frontend (HTML/CSS/JS)
STATIC_DIR = os.path.join(os.path.dirname(__file__), "static")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


# Pemetaan role agent -> label & emoji yang ramah untuk ditampilkan di web.
TAMPILAN_AGENT = {
    "Customer Service & Client Liaison": ("Customer Service", "🎧"),
    "Prompt Engineer & Product Brief Specialist": ("Prompt Engineer", "🧩"),
    "Ahli Marketing": ("Marketing", "📣"),
    "Ahli Penjualan (Sales)": ("Sales", "💰"),
    "Ahli Business Development": ("Business Development", "🚀"),
    "Ahli Finance": ("Finance", "📊"),
    "Project Director (CEO)": ("Project Director", "👔"),
}

TOTAL_LANGKAH = 7  # jumlah task dalam pipeline


class PermintaanAnalisis(BaseModel):
    ide: str


def _provider_dan_key():
    """Kembalikan (model, nama_env_key) untuk provider yang sedang dipilih."""
    model = os.getenv("MODEL", "groq/llama-3.3-70b-versatile")
    butuh_key = {
        "groq/": "GROQ_API_KEY",
        "openai/": "OPENAI_API_KEY",
        "anthropic/": "ANTHROPIC_API_KEY",
        "gemini/": "GEMINI_API_KEY",
    }
    for prefix, env_name in butuh_key.items():
        if model.startswith(prefix):
            return model, env_name
    return model, None  # mis. ollama -> tidak butuh key


@app.get("/")
def index():
    """Sajikan halaman utama."""
    return FileResponse(os.path.join(STATIC_DIR, "index.html"))


@app.get("/api/health")
def health():
    """Beri tahu frontend apakah konfigurasi (API key) sudah siap."""
    model, env_name = _provider_dan_key()
    siap = True if env_name is None else bool(os.getenv(env_name))
    return {"siap": siap, "model": model, "butuh_key": env_name}


def _stream_analisis(ide: str):
    """Generator yang menjalankan crew di thread terpisah & mengalirkan event."""
    q: "queue.Queue" = queue.Queue()
    langkah = {"n": 0}

    # Dipanggil CrewAI setiap satu task selesai (di thread worker).
    def task_callback(task_output):
        langkah["n"] += 1
        role = getattr(task_output, "agent", "") or ""
        label, emoji = TAMPILAN_AGENT.get(role, (role, "•"))
        q.put(
            {
                "type": "step",
                "langkah": langkah["n"],
                "total": TOTAL_LANGKAH,
                "role": role,
                "label": label,
                "emoji": emoji,
                "output": getattr(task_output, "raw", "") or "",
            }
        )

    def worker():
        try:
            kantor = bangun_kantor(ide, task_callback=task_callback)
            hasil = kantor.kickoff()
            q.put({"type": "final", "output": str(hasil)})
        except Exception as e:  # tampilkan error ke pengguna, jangan crash
            q.put({"type": "error", "message": f"{type(e).__name__}: {e}"})
        finally:
            q.put(None)  # sinyal selesai

    threading.Thread(target=worker, daemon=True).start()

    # Event pembuka
    yield json.dumps({"type": "start", "total": TOTAL_LANGKAH}) + "\n"

    while True:
        item = q.get()
        if item is None:
            break
        yield json.dumps(item, ensure_ascii=False) + "\n"


@app.post("/api/analyze")
def analyze(req: PermintaanAnalisis):
    """Jalankan analisis & alirkan hasilnya sebagai NDJSON."""
    ide = (req.ide or "").strip()
    if not ide:
        def _err():
            yield json.dumps(
                {"type": "error", "message": "Ide tidak boleh kosong."}
            ) + "\n"

        return StreamingResponse(_err(), media_type="application/x-ndjson")

    # Cek API key sebelum mulai (hemat waktu pengguna).
    model, env_name = _provider_dan_key()
    if env_name and not os.getenv(env_name):
        def _err():
            yield json.dumps(
                {
                    "type": "error",
                    "message": (
                        f"{env_name} belum diisi. Buat file .env dan isi "
                        f"{env_name} untuk model '{model}'."
                    ),
                }
            ) + "\n"

        return StreamingResponse(_err(), media_type="application/x-ndjson")

    return StreamingResponse(
        _stream_analisis(ide), media_type="application/x-ndjson"
    )
