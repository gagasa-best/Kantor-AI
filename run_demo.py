"""
run_demo.py
===========
Skrip uji coba non-interaktif: menjalankan Kantor AI dengan satu ide contoh,
lalu menyimpan hasil tiap agent + vonis akhir ke file demo_output.md.

Dipakai hanya untuk demonstrasi/pengujian.
"""

import sys
from crew import bangun_kantor

IDE_DEFAULT = (
    "Saya ingin membuat aplikasi mobile untuk menyewakan sepeda harian "
    "khusus mahasiswa di area kampus. Mahasiswa bisa pinjam sepeda lewat "
    "aplikasi, bayar pakai e-wallet, dan kembalikan di titik parkir kampus."
)

# Ide bisa dikirim lewat argumen command line:
#   python run_demo.py "ide bisnis Anda di sini"
IDE_CONTOH = " ".join(sys.argv[1:]).strip() or IDE_DEFAULT

# Label ramah untuk tiap role.
LABEL = {
    "Customer Service & Client Liaison": "🎧 Customer Service",
    "Prompt Engineer & Product Brief Specialist": "🧩 Prompt Engineer",
    "Ahli Marketing": "📣 Marketing",
    "Ahli Penjualan (Sales)": "💰 Sales",
    "Ahli Business Development": "🚀 Business Development",
    "Ahli Finance": "📊 Finance",
    "Project Director (CEO)": "👔 Project Director",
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
    tulis("# Hasil Uji Coba Kantor AI\n")
    tulis(f"**Ide yang diuji:** {IDE_CONTOH}\n")
    kantor = bangun_kantor(IDE_CONTOH, task_callback=callback)
    hasil = kantor.kickoff()
    tulis("\n\n# ===== VONIS AKHIR (Project Director) =====\n")
    tulis(str(hasil))
    OUT.close()
    print("SELESAI: hasil tersimpan di demo_output.md")


if __name__ == "__main__":
    sys.exit(main())
