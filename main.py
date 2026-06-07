"""
main.py
=======
Pintu masuk program. Jalankan dengan:

    python main.py

Program akan menanyakan ide Anda, lalu "Kantor AI" akan menganalisisnya
dari berbagai sudut (SWOT) dan memberi vonis akhir yang tegas.
"""

import os
import sys

from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown

from crew import bangun_kantor

console = Console()


def cek_konfigurasi() -> bool:
    """Pastikan API key sudah diisi sebelum menjalankan agent."""
    load_dotenv()
    model = os.getenv("MODEL", "groq/llama-3.3-70b-versatile")

    # Tentukan API key mana yang diperlukan berdasarkan provider di MODEL.
    butuh_key = {
        "groq/": "GROQ_API_KEY",
        "openai/": "OPENAI_API_KEY",
        "anthropic/": "ANTHROPIC_API_KEY",
        "gemini/": "GEMINI_API_KEY",
    }

    for prefix, env_name in butuh_key.items():
        if model.startswith(prefix) and not os.getenv(env_name):
            console.print(
                Panel(
                    f"[bold red]Konfigurasi belum lengkap![/bold red]\n\n"
                    f"Model yang dipilih: [yellow]{model}[/yellow]\n"
                    f"Tapi [yellow]{env_name}[/yellow] masih kosong.\n\n"
                    f"Langkah perbaikan:\n"
                    f"1. Salin file:  [cyan]cp .env.example .env[/cyan]\n"
                    f"2. Buka file [cyan].env[/cyan] dan isi [yellow]{env_name}[/yellow].",
                    title="Setup Diperlukan",
                    border_style="red",
                )
            )
            return False
    return True


def main() -> None:
    console.print(
        Panel(
            "[bold cyan]KANTOR AI[/bold cyan] - Agensi Digital Virtual\n"
            "Tim AI yang menganalisis ide produk Anda dengan jujur & tegas.\n"
            "[dim]Customer Service - Prompt Engineer - Marketing - Sales - "
            "Business Dev - Finance - Director[/dim]",
            border_style="cyan",
        )
    )

    if not cek_konfigurasi():
        sys.exit(1)

    # Ambil ide dari customer.
    console.print(
        "\n[bold]Ceritakan ide produk Anda[/bold] "
        "(webapp / aplikasi / landing page).\n"
        "[dim]Contoh: 'Saya ingin membuat aplikasi untuk menyewakan sepeda "
        "harian di kampus.'[/dim]\n"
    )
    ide = console.input("[bold green]Ide Anda > [/bold green]").strip()

    if not ide:
        console.print("[red]Ide tidak boleh kosong. Program berhenti.[/red]")
        sys.exit(1)

    console.print(
        "\n[bold yellow]Tim Kantor AI sedang rapat menganalisis ide Anda...[/bold yellow]"
        "\n[dim](proses ini bisa memakan waktu 1-3 menit)[/dim]\n"
    )

    # Jalankan crew.
    kantor = bangun_kantor(ide)
    hasil = kantor.kickoff()

    # Tampilkan hasil akhir.
    console.print("\n")
    console.print(
        Panel(
            Markdown(str(hasil)),
            title="[bold]HASIL ANALISIS & VONIS KANTOR AI[/bold]",
            border_style="green",
        )
    )


if __name__ == "__main__":
    main()
