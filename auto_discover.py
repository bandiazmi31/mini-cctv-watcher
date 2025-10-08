import pandas as pd
import ipaddress
import socket
import subprocess
from concurrent.futures import ThreadPoolExecutor

def ping(ip):
    try:
        subprocess.check_output(["ping", "-n", "1", "-w", "200", ip], stderr=subprocess.DEVNULL)
        return True
    except subprocess.CalledProcessError:
        return False

def check_port(ip, port, timeout=0.3):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    try:
        s.connect((ip, port))
        s.close()
        return True
    except:
        return False

def scan_cctv(subnet):
    active_cctv = []
    with ThreadPoolExecutor(max_workers=60) as executor:
        ips = [str(ip) for ip in ipaddress.IPv4Network(subnet, strict=False)]
        for ip in ips:
            if ping(ip) and check_port(ip, 554):  # RTSP port check
                active_cctv.append(ip)
    return active_cctv

def update_excel(cctv_ips, excel_path="data/devices.xlsx"):
    df = pd.read_excel(excel_path)
    existing_ips = df["IP Address"].astype(str).tolist()
    new_devices = [ip for ip in cctv_ips if ip not in existing_ips]

    for ip in new_devices:
        df.loc[len(df)] = [f"CCTV-{ip.split('.')[-1]}", ip, "Auto detected via RTSP port 554"]

    df.to_excel(excel_path, index=False)
    return new_devices

if __name__ == "__main__":
    subnet = input("Masukkan subnet (contoh 192.168.1.0/24): ").strip()
    print(f"🔍 Scanning {subnet} untuk device CCTV...")
    found = scan_cctv(subnet)
    print(f"✅ CCTV aktif terdeteksi: {len(found)} unit")

    new = update_excel(found)
    if new:
        print(f"🆕 Device CCTV baru ditambahkan: {new}")
    else:
        print("✨ Tidak ada CCTV baru.")
