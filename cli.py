from __future__ import annotations

from pathlib import Path
import typer
from rich.console import Console
from rich.table import Table

from checker import check_usages, load_board
from parser import parse_file

app = typer.Typer(help="ESP32 / Arduino Pinout & Devre Doğrulayıcı CLI")
console = Console()


@app.command()
def check(
    file: Path = typer.Argument(..., exists=True, help="Kontrol edilecek .ino / .cpp dosyası"),
    board: str = typer.Option("esp32_devkit_v1", "--board", "-b", help="Kart ID (boards/ içindeki JSON adı)"),
):
    """Kaynak dosyadaki pin kullanımlarını seçilen kartın kurallarına göre denetler."""
    try:
        board_data = load_board(board)
    except FileNotFoundError as e:
        console.print(f"[bold red]Hata:[/bold red] {e}")
        raise typer.Exit(code=1)

    usages = parse_file(file)
    if not usages:
        console.print("[yellow]Dosyada hiç pin kullanımı bulunamadı.[/yellow]")
        raise typer.Exit(code=0)

    issues = check_usages(usages, board_data)
    if not issues:
        console.print(f"[bold green]Temiz![/bold green] {board_data['name']} için sorun bulunamadı.")
        raise typer.Exit(code=0)

    table = Table(title=f"esp-pincheck | {file.name} ({board_data['name']})")
    table.add_column("Seviye", style="bold")
    table.add_column("Pin", justify="right")
    table.add_column("Satır", justify="right")
    table.add_column("Kural")
    table.add_column("Açıklama")

    error_count = 0
    for iss in issues:
        if iss.severity == "ERROR":
            sev = "[red]ERROR[/red]"
            error_count += 1
        else:
            sev = "[yellow]WARN[/yellow]"
        line_str = str(iss.line) if iss.line > 0 else "-"
        table.add_row(sev, f"GPIO {iss.pin}", line_str, iss.rule, iss.message)

    console.print(table)
    if error_count > 0:
        raise typer.Exit(code=1)


if __name__ == "__main__":
    app()
