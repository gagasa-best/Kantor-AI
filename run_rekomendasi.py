"""
run_rekomendasi.py
==================
Menjalankan Kantor AI dalam MODE REKOMENDASI: user punya aset, belum punya
ide bisnis. Tim AI mengusulkan & merekomendasikan bisnis terbaik.

Pakai:
    python run_rekomendasi.py "deskripsi aset Anda"
"""

import sys
from crew import bangun_kantor_rekomendasi

ASET_DEFAULT = (
    "Saya punya ruko 3 lantai di Kelapa Gading, Jakarta Utara. Lantai 1 di "
    "pinggir jalan yang cukup ramai, lantai 2 dan 3 saat ini kosong. Saya "
    "punya modal tunai terbatas dan ingin memulai sebuah bisnis, tapi belum "
    "tahu bisnis apa yang paling cocok untuk aset ini."
)
ASET = " ".join(sys.argv[1:]).strip() or ASET_DEFAULT

LABEL = {
    "Customer Service & Client Liaison": "🎧 Customer Service",
    "Ahli Business Development": "🚀 Business Development (Usul Ide)",
    "Ahli Marketing": "📣 Marketing (Penilaian)",
    "Ahli Penjualan (Sales)": "💰 Sales (Penilaian)",
    "Ahli Finance": "📊 Finance (Penilaian)",
    "Project Director (CEO)": "👔 Project Director (Rekomendasi Akhir)",
    "Ahli HR & Operasional": "🧑\u200d💼 HR & Operasional (Kebutuhan Karyawan)",
}

OUT = open("demo_output.md", "w", encoding="utf-8")
langkah = {"n": 0}


def tulis(teks=""):
    OUT.write(teks + "\n")
    OUT.flush()


def callback(task_output):
    langkah["n"] += 1
    role = getattr(task_output, "agent", "") or ""
    label = LABEL.get(role, role)
    raw = getattr(task_output, "raw", "") or ""
    tulis(f"\n## Langkah {langkah['n']}/7 — {label}\n")
    tulis(raw)
    tulis("\n---")


def main():
    tulis("# Hasil MODE REKOMENDASI — Kantor AI\n")
    tulis(f"**Aset yang dianalisis:** {ASET}\n")
    kantor = bangun_kantor_rekomendasi(ASET, task_callback=callback)
    hasil = kantor.kickoff()
    tulis("\n\n# ===== REKOMENDASI AKHIR (Project Director) =====\n")
    tulis(str(hasil))
    OUT.close()
    print("SELESAI: hasil tersimpan di demo_output.md")


if __name__ == "__main__":
    sys.exit(main())
