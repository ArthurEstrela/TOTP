import pyotp
import qrcode
import time
import os
from rich.console import Console
from rich.layout import Layout
from rich.panel import Panel
from rich.progress import Progress, BarColumn, TextColumn
from rich.live import Live
from rich.table import Table
from datetime import datetime

# Configurações Iniciais
# ----------------------
ISSUER_NAME = "SeminarioMFA"
USER_EMAIL = "aluno@universidade.edu"

# AJUSTE MANUAL (em segundos): Se o código não bater com o celular, 
# mude este valor (ex: -5, 10, etc) até sincronizar perfeitamente.
TIME_OFFSET = 0 

# 1. Geração da Semente
secret = pyotp.random_base32()

# 2. Configuração do TOTP
totp = pyotp.TOTP(secret)
provisioning_uri = totp.provisioning_uri(name=USER_EMAIL, issuer_name=ISSUER_NAME)

console = Console()

def generate_qr_terminal(uri):
    """Gera um QR Code legível diretamente no terminal."""
    qr = qrcode.QRCode(version=1, box_size=1, border=4)
    qr.add_data(uri)
    qr.make(fit=True)
    qr.print_ascii(invert=True)

def create_display_layout(token, remaining_time, epoch, time_step):
    """Cria a interface visual usando a biblioteca Rich."""
    layout = Layout()
    
    # Painel Principal com o Código
    token_panel = Panel(
        f"[bold white on blue]  {token[0:3]} {token[3:6]}  [/bold white on blue]",
        title="[bold green]CÓDIGO ATUAL[/bold green]",
        expand=False,
        padding=(1, 4)
    )
    
    # Detalhes técnicos do cálculo
    tech_details = Table.grid(padding=1)
    tech_details.add_row("[bold]Unix Epoch (+Offset):[/bold]", f"[magenta]{epoch}[/magenta] s")
    tech_details.add_row("[bold]Janela (T):[/bold]", f"floor({epoch} / 30) = [magenta]{time_step}[/magenta]")
    tech_details.add_row("[bold]Offset Manual:[/bold]", f"[yellow]{TIME_OFFSET}s[/yellow]")

    main_content = Table.grid(expand=True)
    main_content.add_row(token_panel)
    main_content.add_row(Panel(tech_details, title="Cálculo 'Sob o Capô'"))

    layout.update(
        Panel(main_content, title=f"Demonstração MFA - {ISSUER_NAME}", border_style="bright_blue")
    )
    
    return layout

def main():
    # Limpa o console inicial
    os.system('cls' if os.name == 'nt' else 'clear')
    
    console.print("[bold green]=== Demonstração Técnica: Como funciona o TOTP ===[/bold green]\n")
    console.print("1. Escaneie o QR Code abaixo com seu Google Authenticator ou Authy:")
    
    generate_qr_terminal(provisioning_uri)
    
    console.print(f"\n[dim]URI de Pareamento: {provisioning_uri}[/dim]")
    console.print("\n[bold yellow]Pressione CTRL+C para encerrar a demonstração.[/bold yellow]\n")
    
    time.sleep(2)

    try:
        with Live(console=console, refresh_per_second=4) as live:
            while True:
                # Aplicamos o OFFSET aqui para o cálculo
                current_epoch = int(time.time()) + TIME_OFFSET
                current_token = totp.at(current_epoch)
                time_step = current_epoch // 30
                remaining_seconds = 30 - (current_epoch % 30)
                
                layout = create_display_layout(current_token, remaining_seconds, current_epoch, time_step)
                
                progress = Progress(
                    TextColumn("[bold blue]Expira em: {task.fields[rem]}s"),
                    BarColumn(bar_width=40, complete_style="green", finished_style="red"),
                )
                progress.add_task("timer", total=30, completed=30-remaining_seconds, rem=remaining_seconds)
                
                final_render = Table.grid()
                final_render.add_row(layout)
                final_render.add_row(Panel(progress, title="Tempo Restante da Janela"))
                
                live.update(final_render)
                time.sleep(0.25)
                
    except KeyboardInterrupt:
        console.print("\n[bold red]Demonstração encerrada.[/bold red]")

if __name__ == "__main__":
    main()
