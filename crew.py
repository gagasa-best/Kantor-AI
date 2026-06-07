"""
crew.py
=======
Merakit "Kantor AI": menggabungkan para agent dan task menjadi satu Crew
yang siap dijalankan.

Kita memakai Process.sequential: para agent bekerja berurutan dan saling
mengoper hasil (lewat parameter `context` di tasks.py). Ini membuat alur
mudah diprediksi sekaligus tetap "saling terhubung".
"""

from typing import Callable, Optional

from crewai import Crew, Process

import agents
import tasks


def bangun_kantor(
    ide_customer: str,
    task_callback: Optional[Callable] = None,
) -> Crew:
    """Rakit seluruh tim & alur kerja untuk satu ide customer.

    Parameter:
        ide_customer  : ide produk dari customer.
        task_callback : (opsional) fungsi yang dipanggil setiap satu task/agent
                        selesai. Menerima objek TaskOutput. Dipakai oleh web app
                        untuk menampilkan progress tiap agent secara live.
    """

    # --- 1. Rekrut para agent ---
    cs = agents.customer_service()
    pe = agents.prompt_engineer()
    mkt = agents.marketing_expert()
    sls = agents.sales_expert()
    biz = agents.business_development()
    fin = agents.finance_expert()
    ceo = agents.project_director()

    # --- 2. Susun alur kerja (task) ---
    t_intake = tasks.task_intake(cs, ide_customer)
    t_brief = tasks.task_brief(pe, t_intake)

    t_mkt = tasks.task_swot_marketing(mkt, t_brief)
    t_sls = tasks.task_swot_sales(sls, t_brief)
    t_biz = tasks.task_swot_bizdev(biz, t_brief)
    t_fin = tasks.task_swot_finance(fin, t_brief)

    t_vonis = tasks.task_vonis_akhir(ceo, [t_mkt, t_sls, t_biz, t_fin])

    # --- 3. Bentuk Crew (kantornya) ---
    return Crew(
        agents=[cs, pe, mkt, sls, biz, fin, ceo],
        tasks=[t_intake, t_brief, t_mkt, t_sls, t_biz, t_fin, t_vonis],
        process=Process.sequential,
        verbose=True,
        task_callback=task_callback,
    )



def bangun_kantor_rekomendasi(
    aset_user: str,
    task_callback: Optional[Callable] = None,
) -> Crew:
    """Rakit tim untuk MODE REKOMENDASI: user punya aset, belum punya ide.

    Tim AI akan mengusulkan kandidat bisnis, menilainya dari berbagai sudut,
    lalu memberi rekomendasi bisnis terbaik untuk dijalankan beserta roadmap.

    Parameter:
        aset_user     : deskripsi aset/sumber daya yang dimiliki user.
        task_callback : (opsional) callback progress per-agent untuk web app.
    """

    # --- 1. Rekrut para agent ---
    cs = agents.customer_service()
    biz = agents.business_development()
    mkt = agents.marketing_expert()
    sls = agents.sales_expert()
    fin = agents.finance_expert()
    ceo = agents.project_director()
    hrd = agents.hr_operations()

    # --- 2. Susun alur kerja (task) ---
    t_intake = tasks.task_intake_aset(cs, aset_user)
    t_ide = tasks.task_generate_ide(biz, t_intake)

    t_mkt = tasks.task_eval_marketing(mkt, t_ide)
    t_sls = tasks.task_eval_sales(sls, t_ide)
    t_fin = tasks.task_eval_finance(fin, t_ide)

    t_rekom = tasks.task_rekomendasi_akhir(ceo, [t_mkt, t_sls, t_fin], t_ide)
    # Setelah ada rekomendasi utama, HR menentukan kebutuhan karyawan untuk
    # bisnis yang dipilih.
    t_karyawan = tasks.task_kebutuhan_karyawan(hrd, t_rekom)

    # --- 3. Bentuk Crew ---
    return Crew(
        agents=[cs, biz, mkt, sls, fin, ceo, hrd],
        tasks=[t_intake, t_ide, t_mkt, t_sls, t_fin, t_rekom, t_karyawan],
        process=Process.sequential,
        verbose=True,
        task_callback=task_callback,
    )


def bangun_sop_kpi(
    bisnis_terpilih: str,
    task_callback: Optional[Callable] = None,
) -> Crew:
    """MODE 3: dijalankan SETELAH user setuju pada satu bisnis.

    Ahli HR & Operasional menyusun SOP kerja + KPI yang siap pakai untuk
    bisnis yang sudah dipilih.

    Parameter:
        bisnis_terpilih : deskripsi bisnis yang sudah disetujui untuk dijalankan.
        task_callback   : (opsional) callback progress per-agent untuk web app.
    """
    hrd = agents.hr_operations()

    t_sop = tasks.task_sop(hrd, bisnis_terpilih)
    t_kpi = tasks.task_kpi(hrd, bisnis_terpilih, t_sop)

    return Crew(
        agents=[hrd],
        tasks=[t_sop, t_kpi],
        process=Process.sequential,
        verbose=True,
        task_callback=task_callback,
    )
