"""
llm_config.py
=============
Satu tempat untuk mengatur "otak" (LLM) yang dipakai semua agent.

Model dipilih lewat variabel MODEL di file .env, sehingga Anda bisa
berganti provider TANPA mengubah kode:

    Groq      -> MODEL=groq/llama-3.3-70b-versatile   (GRATIS)
    Gemini    -> MODEL=gemini/gemini-2.5-flash        (GRATIS)
    Lokal     -> MODEL=ollama/llama3.1                (GRATIS, lokal)
    OpenAI    -> MODEL=openai/gpt-4o-mini
    Anthropic -> MODEL=anthropic/claude-3-5-sonnet-20241022

CrewAI memakai LiteLLM di balik layar, jadi format "provider/model" ini
otomatis dikenali.

CATATAN TEKNIS (penting untuk Groq):
    CrewAI menandai pesan dengan properti internal 'cache_breakpoint' untuk
    fitur prompt-caching. Provider bawaan (OpenAI/Gemini/Anthropic) tahu cara
    membersihkannya, TAPI provider via jalur LiteLLM (seperti Groq) tidak,
    sehingga Groq menolak permintaan dengan error "property 'cache_breakpoint'
    is unsupported".
    Solusinya: kita buat subclass kecil yang membuang properti itu sebelum
    permintaan dikirim. Ini TIDAK mengubah file library CrewAI.
"""

import os
import re
import time
import logging
from typing import ClassVar

from dotenv import load_dotenv
from crewai import LLM
from crewai.llms.cache import CACHE_BREAKPOINT_KEY

# Muat isi file .env ke environment variables
load_dotenv()

logger = logging.getLogger("kantor-ai")


class CleanLLM(LLM):
    """LLM yang:
    1. Membersihkan properti 'cache_breakpoint' yang tidak didukung sebagian
       provider (mis. Groq) pada jalur LiteLLM.
    2. Menangani rate limit (batas token/menit) secara cerdas: membaca berapa
       detik harus menunggu dari pesan error Groq, lalu menunggu & mencoba
       lagi. Ini penting agar tier GRATIS tetap berjalan mulus.
    """

    # Berapa kali mencoba ulang saat kena rate limit sebelum menyerah.
    MAKS_PERCOBAAN: ClassVar[int] = 8
    # Jeda default (detik) bila waktu tunggu tidak bisa dibaca dari error.
    JEDA_DEFAULT: ClassVar[float] = 12.0

    def _format_messages_for_provider(self, messages):
        formatted = super()._format_messages_for_provider(messages)
        for msg in formatted:
            if isinstance(msg, dict):
                msg.pop(CACHE_BREAKPOINT_KEY, None)
        return formatted

    def call(self, *args, **kwargs):
        for percobaan in range(1, self.MAKS_PERCOBAAN + 1):
            try:
                return super().call(*args, **kwargs)
            except Exception as e:
                pesan = str(e)
                kena_limit = (
                    "rate_limit" in pesan.lower()
                    or "ratelimat" in pesan.lower()
                    or "RateLimit" in type(e).__name__
                )
                if not kena_limit or percobaan == self.MAKS_PERCOBAAN:
                    raise
                # Coba baca "try again in X.Xs" dari pesan Groq.
                cocok = re.search(r"try again in ([\d.]+)s", pesan)
                jeda = float(cocok.group(1)) + 1.0 if cocok else self.JEDA_DEFAULT
                logger.warning(
                    "Kena rate limit (percobaan %d/%d). Menunggu %.1f detik lalu "
                    "mencoba lagi...",
                    percobaan,
                    self.MAKS_PERCOBAAN,
                    jeda,
                )
                time.sleep(jeda)


def get_llm() -> LLM:
    """Buat objek LLM sesuai konfigurasi di .env."""
    model = os.getenv("MODEL", "groq/llama-3.3-70b-versatile")

    kwargs = {
        "model": model,
        # temperature rendah = jawaban lebih fokus & konsisten (cocok untuk analisis)
        "temperature": 0.4,
        # Batas panjang jawaban tiap agent. Dinaikkan agar output detail
        # (tabel modal, SOP, KPI, langkah operasional) tidak terpotong.
        # Bisa diatur lewat .env: MAX_TOKENS=4000
        "max_tokens": int(os.getenv("MAX_TOKENS", "4000")),
    }

    # Khusus model lokal (Ollama), arahkan ke server lokal jika di-set.
    if model.startswith("ollama/"):
        base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        kwargs["base_url"] = base_url

    return CleanLLM(**kwargs)
