"""
tasks.py
========
Definisi alur kerja (tasks) di Kantor AI.

Tiap task = satu pekerjaan untuk satu agent. Yang membuat para agent
"saling terhubung" adalah parameter `context`: output dari task sebelumnya
menjadi bahan masukan untuk task berikutnya. Persis seperti dokumen yang
dioper dari satu meja ke meja lain di kantor sungguhan.

Alur:
  1. Intake (CS)            -> merangkum ide customer
  2. Brief (Prompt Eng.)    -> ubah jadi brief terstruktur  (pakai hasil #1)
  3. SWOT Marketing         -> analisis dari sisi pasar      (pakai hasil #2)
  4. SWOT Sales             -> analisis dari sisi penjualan  (pakai hasil #2)
  5. SWOT Business Dev      -> analisis dari sisi bisnis     (pakai hasil #2)
  6. SWOT Finance           -> analisis dari sisi keuangan   (pakai hasil #2)
  7. Vonis Akhir (Director) -> gabungkan semua & putuskan    (pakai hasil #3-#6)
"""

from crewai import Task


def task_intake(agent, ide_customer: str) -> Task:
    return Task(
        description=(
            "Seorang customer datang dengan ide berikut:\n"
            f'"""\n{ide_customer}\n"""\n\n'
            "Tugas Anda:\n"
            "- Rangkum ide ini dengan bahasa yang jelas.\n"
            "- Identifikasi bagian yang masih kabur atau belum dijelaskan "
            "(target pengguna, masalah yang dipecahkan, wujud akhir).\n"
            "- Tuliskan 3-5 pertanyaan klarifikasi penting yang sebaiknya "
            "ditanyakan ke customer."
        ),
        expected_output=(
            "Ringkasan ide (2-4 kalimat), daftar hal yang masih kabur, dan "
            "daftar pertanyaan klarifikasi."
        ),
        agent=agent,
    )


def task_brief(agent, intake_task) -> Task:
    return Task(
        description=(
            "Berdasarkan ringkasan dari Customer Service, susun BRIEF PRODUK "
            "yang terstruktur untuk ide ini.\n\n"
            "Brief harus memuat:\n"
            "- Tujuan utama produk (1 kalimat).\n"
            "- Jenis produk (webapp / aplikasi / landing page).\n"
            "- Target pengguna.\n"
            "- 3-7 fitur inti (MVP).\n"
            "- Daftar ASUMSI yang masih perlu divalidasi (tandai jelas)."
        ),
        expected_output=(
            "Dokumen brief produk yang rapi dan terstruktur dengan poin-poin "
            "di atas."
        ),
        agent=agent,
        context=[intake_task],
    )


def _swot_template(lensa: str, fokus: str) -> str:
    """Template instruksi SWOT agar konsisten antar ahli."""
    return (
        f"Berdasarkan brief produk dari Prompt Engineer, lakukan ANALISIS SWOT "
        f"dari sudut pandang {lensa}.\n\n"
        f"Fokus khusus Anda: {fokus}\n\n"
        "Format jawaban WAJIB:\n"
        "1. STRENGTHS (Kekuatan) - poin-poin\n"
        "2. WEAKNESSES (Kelemahan) - poin-poin\n"
        "3. OPPORTUNITIES (Peluang) - poin-poin\n"
        "4. THREATS (Ancaman) - poin-poin\n"
        "5. REKOMENDASI - solusi konkret untuk setiap kelemahan/ancaman utama\n"
        "6. SKOR - beri nilai 1-10 untuk kelayakan ide dari sudut pandang Anda, "
        "beserta alasan singkat.\n\n"
        "INGAT: jujur dan tegas. Jangan memuji ide hanya untuk menyenangkan "
        "customer."
    )


def task_swot_marketing(agent, brief_task) -> Task:
    return Task(
        description=_swot_template(
            "MARKETING",
            "ukuran & kejelasan pasar, positioning, kompetitor, daya tarik ke "
            "target audiens.",
        ),
        expected_output="Analisis SWOT marketing lengkap dengan skor 1-10.",
        agent=agent,
        context=[brief_task],
    )


def task_swot_sales(agent, brief_task) -> Task:
    return Task(
        description=_swot_template(
            "SALES / PENJUALAN",
            "kekuatan value proposition, kemudahan menjual, model harga & paket.",
        ),
        expected_output="Analisis SWOT sales lengkap dengan skor 1-10.",
        agent=agent,
        context=[brief_task],
    )


def task_swot_bizdev(agent, brief_task) -> Task:
    return Task(
        description=_swot_template(
            "BUSINESS DEVELOPMENT",
            "model bisnis, skalabilitas, potensi pertumbuhan & kemitraan.",
        ),
        expected_output="Analisis SWOT business development lengkap dengan skor 1-10.",
        agent=agent,
        context=[brief_task],
    )


def task_swot_finance(agent, brief_task) -> Task:
    return Task(
        description=_swot_template(
            "FINANCE / KEUANGAN",
            "perkiraan biaya pembuatan, model pendapatan, ROI, titik impas, "
            "risiko finansial.",
        ),
        expected_output="Analisis SWOT finance lengkap dengan skor 1-10.",
        agent=agent,
        context=[brief_task],
    )


def task_vonis_akhir(agent, swot_tasks: list) -> Task:
    return Task(
        description=(
            "Anda menerima 4 analisis SWOT dari tim ahli (Marketing, Sales, "
            "Business Development, Finance). Gabungkan semuanya menjadi "
            "KEPUTUSAN AKHIR untuk customer.\n\n"
            "Format jawaban WAJIB:\n"
            "=== VONIS IDE ===\n"
            "Pilih SATU dengan tegas: KURANG BAGUS / SETENGAH MATANG / SUDAH BAGUS.\n"
            "Sertakan skor gabungan (rata-rata dari para ahli, skala 1-10).\n\n"
            "=== ALASAN ===\n"
            "Ringkas temuan terpenting dari tiap ahli (poin-poin).\n\n"
            "=== YANG HARUS DIPERBAIKI ===\n"
            "Daftar langkah konkret agar ide ini layak/lebih kuat. Jika ide "
            "sudah bagus, beri langkah agar makin matang.\n\n"
            "=== REKOMENDASI LANGKAH SELANJUTNYA ===\n"
            "Saran roadmap singkat (misalnya: mulai dari MVP berupa landing page, "
            "lalu ...).\n\n"
            "Bersikaplah seperti CEO yang jujur: tegas, membangun, dan tidak "
            "menggantung customer dengan jawaban abu-abu."
        ),
        expected_output=(
            "Laporan keputusan akhir lengkap dengan vonis, alasan, daftar "
            "perbaikan, dan rekomendasi roadmap."
        ),
        agent=agent,
        context=swot_tasks,
    )



# =========================================================================
#  MODE 2: REKOMENDASI DARI ASET
#  (User belum punya ide, tapi punya aset. Tim AI yang mengusulkan bisnis.)
#
#  Alur:
#    1. Intake Aset (CS)            -> rangkum aset & batasan user
#    2. Generate Ide (Business Dev) -> usulkan 5 kandidat bisnis konkret
#    3. Eval Marketing              -> nilai tiap kandidat dari sisi pasar
#    4. Eval Sales                  -> nilai dari sisi kemudahan jual
#    5. Eval Finance                -> nilai dari sisi modal & ROI
#    6. Rekomendasi Akhir (Director)-> ranking + 1 pilihan utama + roadmap
# =========================================================================


def task_intake_aset(agent, aset_user: str) -> Task:
    return Task(
        description=(
            "Seorang calon pengusaha datang. Dia BELUM punya ide bisnis, tetapi "
            "sudah punya aset/sumber daya berikut:\n"
            f'"""\n{aset_user}\n"""\n\n'
            "Tugas Anda:\n"
            "- Rangkum aset & sumber daya yang dimiliki dengan jelas "
            "(properti, lokasi, modal, keahlian, jaringan, dll).\n"
            "- Identifikasi keunggulan unik dari aset tersebut (mis. lokasi "
            "strategis, ukuran, kedekatan dengan pasar).\n"
            "- Catat batasan/informasi yang belum diketahui (mis. perkiraan "
            "modal tunai, waktu yang bisa dicurahkan, preferensi industri)."
        ),
        expected_output=(
            "Ringkasan aset, daftar keunggulan unik, dan daftar informasi yang "
            "masih perlu diketahui."
        ),
        agent=agent,
    )


def task_generate_ide(agent, intake_aset_task) -> Task:
    return Task(
        description=(
            "Berdasarkan ringkasan ASET dari Customer Service, hasilkan "
            "TEPAT 5 KANDIDAT BISNIS yang konkret, realistis, dan "
            "memaksimalkan pemakaian aset tersebut. Pertimbangkan lokasi & "
            "kondisi pasar setempat.\n\n"
            "Untuk SETIAP kandidat, tuliskan:\n"
            "- Nama bisnis / jenis usaha (spesifik, bukan umum).\n"
            "- Penjelasan singkat (1-2 kalimat).\n"
            "- Bagaimana aset yang ada dimanfaatkan secara langsung.\n"
            "- Perkiraan modal awal (kisaran kasar, dalam Rupiah).\n"
            "- Target pelanggan utama.\n\n"
            "Beri nomor 1 sampai 5. Jadilah kreatif TAPI membumi — usulkan "
            "bisnis yang benar-benar bisa dijalankan, bukan angan-angan."
        ),
        expected_output="Daftar 5 kandidat bisnis bernomor dengan detail di atas.",
        agent=agent,
        context=[intake_aset_task],
    )


def _eval_kandidat_template(lensa: str, fokus: str) -> str:
    return (
        f"Anda menerima 5 kandidat bisnis dari Business Development. Nilai "
        f"KELIMA kandidat dari sudut pandang {lensa}.\n\n"
        f"Fokus penilaian Anda: {fokus}\n\n"
        "WAJIB mengikuti format ini (TELITI):\n"
        "Untuk tiap kandidat (1-5), beri:\n"
        "- Skor 1-10 dari sudut pandang Anda.\n"
        "- Alasan (kelebihan & risiko utama secara detail, bukan cuma 1-2 kalimat).\n"
        "- Estimasi KONKRET angka finansial (harga peralatan, biaya bulanan, dll)\n\n"
        "Di akhir, sebutkan 2 kandidat TERBAIK menurut sudut pandang Anda dan "
        "jelaskan DETAIL alasannya dengan angka. Jujur & tegas — kalau ada "
        "kandidat yang lemah, katakan dengan bukti angka."
    )


def task_eval_marketing(agent, ide_task) -> Task:
    return Task(
        description=_eval_kandidat_template(
            "MARKETING",
            "besarnya permintaan pasar di lokasi tersebut, tingkat persaingan, "
            "dan kemudahan menarik pelanggan.",
        ),
        expected_output="Skor & alasan tiap kandidat + 2 kandidat terbaik versi marketing.",
        agent=agent,
        context=[ide_task],
    )


def task_eval_sales(agent, ide_task) -> Task:
    return Task(
        description=_eval_kandidat_template(
            "SALES / PENJUALAN",
            "kecepatan menghasilkan pendapatan, kemudahan menjual, dan potensi "
            "margin keuntungan.",
        ),
        expected_output="Skor & alasan tiap kandidat + 2 kandidat terbaik versi sales.",
        agent=agent,
        context=[ide_task],
    )


def task_eval_finance(agent, ide_task) -> Task:
    return Task(
        description=_eval_kandidat_template(
            "FINANCE / KEUANGAN",
            "kebutuhan modal awal, perkiraan biaya operasional, potensi ROI, "
            "dan seberapa cepat balik modal.",
        ),
        expected_output="Skor & alasan tiap kandidat + 2 kandidat terbaik versi finance.",
        agent=agent,
        context=[ide_task],
    )


def task_rekomendasi_akhir(agent, eval_tasks: list, ide_task) -> Task:
    return Task(
        description=(
            "Anda menerima 5 kandidat bisnis (dari Business Development) beserta "
            "penilaian dari tim Marketing, Sales, dan Finance. Buat REKOMENDASI "
            "AKHIR untuk calon pengusaha.\n\n"
            "⚠️ FORMAT JAWABAN WAJIB SANGAT DETAIL (ini yang membedakan dari AI biasa):\n\n"
            "=== PERINGKAT BISNIS (terbaik ke terburuk) ===\n"
            "Urutkan kelima kandidat dari skor gabungan tertinggi ke terendah. "
            "Sertakan skor gabungan tiap kandidat (skala 1-10).\n\n"
            "=== REKOMENDASI UTAMA ===\n"
            "Pilih SATU bisnis terbaik untuk dijalankan. Jelaskan dengan tegas "
            "kenapa ini pilihan terbaik untuk aset yang dimiliki. Gunakan ANGKA "
            "konkret dari analisis tim (margin, ROI, modal awal, dll).\n\n"
            "=== TABEL MODAL AWAL (DETAIL) ===\n"
            "Buat tabel dengan kolom: Item | Jumlah | Harga Satuan (Rp) | Total (Rp)\n"
            "Contoh:\n"
            "| Meja | 20 | 500,000 | 10,000,000 |\n"
            "| Kursi | 40 | 250,000 | 10,000,000 |\n"
            "(dst)\n"
            "TOTAL MODAL AWAL: [ANGKA]\n\n"
            "=== BIAYA OPERASIONAL BULANAN (DETAIL) ===\n"
            "Tabel dengan: Item | Jumlah/Durasi | Harga | Total per Bulan (Rp)\n"
            "Contoh:\n"
            "| Listrik | 3000 kWh | 2,000/kWh | 6,000,000 |\n"
            "| Internet | 1x | 2,000,000 | 2,000,000 |\n"
            "(dst)\n"
            "TOTAL BIAYA BULANAN: [ANGKA]\n\n"
            "=== PROYEKSI PENDAPATAN BULANAN ===\n"
            "Contoh (untuk coworking):\n"
            "- Dedicated desk: 15 unit × Rp 2,000,000 = Rp 30,000,000\n"
            "- Hot desk: 5 unit × Rp 500,000 = Rp 2,500,000\n"
            "- Meeting room: 2x booking/bulan × Rp 500,000 = Rp 1,000,000\n"
            "TOTAL PENDAPATAN BULANAN: [ANGKA]\n\n"
            "=== TITIK BALIK MODAL (BEP) ===\n"
            "Bulan ke berapa break-even? Hitung: Modal Awal / (Pendapatan - Biaya)\n"
            "Contoh: Rp 100,000,000 / (Rp 33,500,000 - Rp 10,000,000) = 3.9 bulan\n\n"
            "=== DAFTAR BELANJA KONKRET (CHECKLIST) ===\n"
            "Apa yang harus dibeli sebelum buka:\n"
            "- [ ] Meja makan (tipe A, merk B, qty 20, harga Rp…)\n"
            "- [ ] Kursi (tipe C, qty 40, harga Rp…)\n"
            "(dst)\n"
            "Jangan sekadar 'beli furnitur' — harus ada spesifikasi & harga.\n\n"
            "=== LANGKAH OPERASIONAL (KONKRET, BUKAN UMUM) ===\n"
            "Bukan 'promosi' atau 'manajemen'. Harus AKSI:\n"
            "30 hari:\n"
            "  - Hari 1-5: survei kompetitor coworking di daerah (list 5 tempat, catat harga)\n"
            "  - Hari 6-10: renovasi ruang (kontraktor + design)\n"
            "  - Hari 11-20: beli furnitur & peralatan (based daftar di atas)\n"
            "  - Hari 21-30: pasang Google Business, Instagram, ajukan izin usaha\n"
            "60 hari:\n"
            "  - Selesai renovasi, pindah furnitur\n"
            "  - Setup internet, AC, list, keamanan\n"
            "  - Buat template kontrak member & harga paket\n"
            "90 hari:\n"
            "  - Grand opening (undang 20-30 calon member)\n"
            "  - Target 10 member di akhir 90 hari\n\n"
            "=== RISIKO & MITIGASI ===\n"
            "Untuk setiap risiko, beri aksi konkret:\n"
            "Risiko: Sulit cari member di bulan pertama\n"
            "Mitigasi: Partnership dgn co-working lokal, diskon 30% early bird, "
            "sebar flyer ke 50+ kantor kecil di area (target list siap hari 45)\n\n"
            "=== KENAPA KANDIDAT LAIN KALAH ===\n"
            "Jelaskan dengan angka, bukan subjektif.\n\n"
            "Bersikaplah seperti konsultan bisnis senior yang PALING DETAIL. "
            "Setiap klaim harus ada angka. Inilah yang membedakan dari ChatGPT."
        ),
        expected_output=(
            "Laporan rekomendasi SANGAT DETAIL: tabel modal, biaya operasional, "
            "proyeksi pendapatan, BEP, daftar belanja konkret, langkah 30-60-90 "
            "hari yang aksi, dan mitigasi risiko per-item."
        ),
        agent=agent,
        context=[ide_task, *eval_tasks],
    )



# =========================================================================
#  TAMBAHAN: KEBUTUHAN KARYAWAN (dipakai di akhir mode rekomendasi)
# =========================================================================


def task_kebutuhan_karyawan(agent, rekomendasi_task) -> Task:
    return Task(
        description=(
            "Berdasarkan REKOMENDASI BISNIS UTAMA dari Project Director, tentukan "
            "KEBUTUHAN KARYAWAN secara konkret & hemat (jangan boros posisi).\n\n"
            "⚠️ FORMAT JAWABAN WAJIB:\n\n"
            "=== APAKAH PERLU KARYAWAN? ===\n"
            "Jawab tegas: PERLU / TIDAK PERLU / BISA DITUNDA — sertakan alasan "
            "bisnisnya.\n\n"
            "=== STRUKTUR TIM (TABEL) ===\n"
            "Buat tabel dengan kolom:\n"
            "| Posisi | Jumlah Orang | Status | Estimasi Gaji/bulan (Rp) |\n"
            "Kolom Status diisi: 'Wajib di awal' atau 'Bisa menyusul'.\n"
            "Contoh:\n"
            "| Community Manager | 1 | Wajib di awal | 5,000,000 |\n"
            "| Staf Kebersihan | 1 | Wajib di awal | 3,000,000 |\n\n"
            "=== JOB DESCRIPTION TIAP POSISI ===\n"
            "Untuk SETIAP posisi, tuliskan:\n"
            "- Tugas utama (3-5 poin konkret).\n"
            "- Jam kerja.\n"
            "- Kualifikasi minimal.\n\n"
            "=== TOTAL BIAYA SDM PER BULAN ===\n"
            "Jumlahkan seluruh gaji = [ANGKA].\n\n"
            "Prinsip Anda: hemat & realistis. Hanya rekomendasikan posisi yang "
            "benar-benar dibutuhkan agar bisnis bisa jalan di awal."
        ),
        expected_output=(
            "Analisis kebutuhan karyawan: keputusan perlu/tidak, tabel struktur "
            "tim, job description tiap posisi, dan total biaya SDM per bulan."
        ),
        agent=agent,
        context=[rekomendasi_task],
    )


# =========================================================================
#  MODE 3: SOP & KPI (dijalankan SETELAH user setuju pada satu bisnis)
# =========================================================================


def task_sop(agent, bisnis: str) -> Task:
    return Task(
        description=(
            f"Buat STANDARD OPERATING PROCEDURE (SOP) yang siap pakai untuk "
            f"bisnis berikut:\n\"{bisnis}\"\n\n"
            "Buat SOP untuk MINIMAL 4 proses operasional paling penting "
            "(contoh untuk coworking: 1. Pendaftaran member baru, 2. Check-in "
            "harian, 3. Booking ruang meeting, 4. Penanganan komplain, "
            "5. Pembersihan & buka-tutup tempat).\n\n"
            "Untuk SETIAP SOP, format WAJIB:\n"
            "**SOP [nomor]: [Nama Proses]**\n"
            "- Tujuan: ...\n"
            "- Penanggung jawab: [posisi]\n"
            "- Langkah-langkah:\n"
            "  1. ... (konkret, bisa langsung dikerjakan)\n"
            "  2. ...\n"
            "  (dst)\n"
            "- Standar mutu / catatan penting: ...\n\n"
            "Tulis sejelas mungkin sehingga karyawan baru pun bisa langsung "
            "mengikutinya tanpa banyak bertanya."
        ),
        expected_output="Kumpulan minimal 4 SOP operasional lengkap & siap pakai.",
        agent=agent,
    )


def task_kpi(agent, bisnis: str, sop_task) -> Task:
    return Task(
        description=(
            f"Buat KPI (Key Performance Indicator) untuk bisnis:\n\"{bisnis}\"\n\n"
            "Buat KPI untuk bisnis secara keseluruhan DAN untuk tiap posisi "
            "karyawan utama. Gunakan SOP yang sudah dibuat sebagai acuan.\n\n"
            "FORMAT WAJIB berupa tabel:\n"
            "| Posisi/Area | Nama KPI | Target Angka | Cara Mengukur | Periode |\n"
            "Contoh:\n"
            "| Community Manager | Jumlah member baru | 10 member | Data pendaftaran | Bulanan |\n"
            "| Bisnis | Tingkat okupansi meja | 70% | Meja terpakai / total meja | Bulanan |\n\n"
            "Aturan: SEMUA KPI harus berupa ANGKA yang bisa diukur (jangan pakai "
            "kata sifat seperti 'baik' atau 'memuaskan'). Sertakan minimal 8 KPI."
        ),
        expected_output="Tabel KPI terukur (minimal 8) untuk bisnis & tiap posisi.",
        agent=agent,
        context=[sop_task],
    )
