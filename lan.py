"""Start the classroom server on a selected private IPv4 interface."""

import os
import socket
import sys
import subprocess
from ipaddress import ip_address, ip_network


def addresses():
    networks = [
        ip_network(x) for x in ("192.168.0.0/16", "10.0.0.0/8", "172.16.0.0/12")
    ]
    rows = socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET)
    return sorted(
        {row[4][0] for row in rows if any(ip_address(row[4][0]) in n for n in networks)}
    )


if __name__ == "__main__":
    ips = addresses()
    if not ips:
        sys.exit("Khong tim thay IP noi bo. Hay ket noi Wi-Fi cua lop hoc.")
    print(
        "Chi dung mang rieng tin cay. Dat ADMIN_PASSWORD truoc khi dung du lieu that."
    )
    for i, addr in enumerate(ips, 1):
        print(i, addr)
    choice = "1"
    if len(ips) > 1:
        choice = input(
            "Chon so thu tu IP Wi-Fi / Ethernet cua lop (kiem tra bang ipconfig): "
        ).strip()
        if choice not in {str(i + 1) for i in range(len(ips))}:
            sys.exit("Lua chon khong hop le.")
    ip = ips[int(choice) - 1]
    print(f"Mo http://{ip}:8501 tren may giao vien. Nhan Ctrl+C de dung.", flush=True)
    sys.exit(
        subprocess.call(
            [
                sys.executable,
                "-m",
                "streamlit",
                "run",
                "app.py",
                "--server.address",
                ip,
                "--browser.serverAddress",
                ip,
                "--server.port",
                "8501",
            ],
            env=dict(os.environ, EDUEXAM_LAN=ip),
        )
    )
