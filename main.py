import pandas as pd
import time
from rich.console import Console
from rich.table import Table
from rich.live import Live
from datetime import datetime
from core.ping_client import check_device_status
from core.command_parser import parse_command

console = Console()

# Load device list dari Excel
df = pd.read_excel("data/devices.xlsx")
devices = {
    row["Device Name"].lower(): {
        "ip": row["IP Address"],
        "desc": row.get("Description", "")
    }
    for _, row in df.iterrows()
}

console.print("[bold cyan]🧠 BenAI Network Watcher Excel Edition — v2 (Live Monitor Mode)[/bold cyan]")
console.print("Ketik [green]'cek device-a'[/green], [green]'cek semua'[/green], atau [green]'monitor'[/green]\n")

def create_table(status_data):
    table = Table(title=f"📡 Device Status — {datetime.now().strftime('%H:%M:%S')}")
    table.add_column("Device", style="bold")
    table.add_column("IP Address")
    table.add_column("Status")
    table.add_column("Ping (ms)")
    table.add_column("Description")

    for name, info in status_data.items():
        color = "green" if info["status"] else "red"
        ping_str = str(info["ping"]) if info["ping"] is not None else "-"
        status_str = "[green]ONLINE[/green]" if info["status"] else "[red]OFFLINE[/red]"
        table.add_row(name.upper(), info["ip"], status_str, ping_str, info["desc"], style=color)
    return table

while True:
    user_input = input("BenAI > ").strip()
    if user_input in ["exit", "quit"]:
        break

    command = parse_command(user_input)
    if not command:
        console.print("🤔 Gak ngerti perintah itu...")
        continue

    if command == "ping":
        target = next((k for k in devices.keys() if k in user_input), None)
        if not target:
            console.print("⚠️  Device tidak ditemukan di Excel.")
            continue

        ip = devices[target]["ip"]
        status, ping_time = check_device_status(ip)
        if status:
            console.print(f"✅ {target.upper()} ({ip}) ONLINE — {ping_time} ms")
        else:
            console.print(f"❌ {target.upper()} ({ip}) OFFLINE")

    elif command == "ping_all":
        console.print("[bold yellow]📡 Mengecek semua device...[/bold yellow]")
        for name, info in devices.items():
            status, ping_time = check_device_status(info["ip"])
            if status:
                console.print(f"✅ {name.upper()} ({info['ip']}) — {ping_time} ms")
            else:
                console.print(f"❌ {name.upper()} ({info['ip']}) OFFLINE")

    elif command == "monitor":
        console.print("[bold yellow]🖥️  Memulai live monitoring... Tekan Ctrl+C untuk berhenti[/bold yellow]")
        try:
            with Live(refresh_per_second=1, console=console) as live:
                while True:
                    status_data = {}
                    for name, info in devices.items():
                        status, ping_time = check_device_status(info["ip"])
                        status_data[name] = {
                            "ip": info["ip"],
                            "desc": info["desc"],
                            "status": status,
                            "ping": ping_time
                        }
                    table = create_table(status_data)
                    live.update(table)
                    time.sleep(10)  # refresh setiap 10 detik
        except KeyboardInterrupt:
            console.print("\n[bold red]🛑 Monitoring dihentikan.[/bold red]")
