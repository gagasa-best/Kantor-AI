"""
run_sop_kpi.py
==============
MODE 3: dijalankan SETELAH user setuju pada satu bisnis. Ahli HR &
Operasional menyusun SOP kerja + KPI siap pakai.

Pakai:
    python run_sop_kpi.py "deskripsi bisnis yang sudah dipilih"
"""

import sys
from crew import bangun_sop_kpi

BISNIS_DEFAULT = (
    "Coworking space di ruko 3 lantai Kelapa Gading, Jakarta Utara. Lantai 1 "
    "lounge + resepsionis, lantai 2-3 ruang kerja (dedicated desk, hot desk, "
    "dan ruang meeting). Target: wirausaha, pekerja lepas, dan tim startup."
)
BISNIS = " ".join(sys.argv[1:]).strip() or BISNIS_DEFAULT

LABEL = {
    "Ahli HR & Operasional": "🧑\u200d💼 HR & Operasional",
}

OUT = open("sop_kpi_output.md", "w", encoding="utf-8")
langkah = {"n": 0}
JUDUL = {1: "SOP KERJA", 2: "KPI"}


def tulis(teks=""):
    OUT.write(teks + "\n")
    OUT.flush()


def callback(task_output):
    langkah["n"] += 1
    raw = getattr(task_output, "raw", "") or ""
    tulis(f"\n## {JUDUL.get(langkah['n'], 'Bagian')} {langkah['n']}/2\n")
    tulis(raw)
    tulis("\n---")


def main():
    tulis("# SOP & KPI — Kantor AI\n")
    tulis(f"**Bisnis yang dipilih:** {BISNIS}\n")
    crew = bangun_sop_kpi(BISNIS, task_callback=callback)
    hasil = crew.kickoff()
    OUT.close()
    print("SELESAI: hasil tersimpan di sop_kpi_output.md")


if __name__ == "__main__":
    sys.exit(main())
