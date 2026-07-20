import tkinter as tk
from tkinter import ttk
import subprocess
import ipaddress
import threading
import socket

def get_subnet():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ".".join(ip.split(".")[:3]) + ".0/24"
    except:
        return "192.168.1.0/24"

def scan():
    results.delete(*results.get_children())
    current.set("")
    start_btn.config(state="disabled")

    def worker():
        cidr = subnet.get().strip()
        online = 0
        try:
            net = ipaddress.ip_network(cidr, strict=False)
            for ip in net.hosts():
                ip_str = str(ip)
                current.set(f"Scanning: {ip_str}")
                r = subprocess.run(["ping", "-n", "1", "-w", "300", ip_str],
                                   capture_output=True, text=True, creationflags=subprocess.CREATE_NO_WINDOW)
                alive = "Reply from" in r.stdout
                if alive:
                    online += 1
                    results.insert("", "end", values=(ip_str, "Online"))
                elif not only_online.get():
                    results.insert("", "end", values=(ip_str, "Offline"))
                results.yview_moveto(1)
                status.set(f"{online} online | {cidr}")
        except:
            status.set("Invalid subnet")
        current.set("")
        start_btn.config(state="normal")

    threading.Thread(target=worker, daemon=True).start()

root = tk.Tk()
root.title("LAN Ping Scanner")
root.resizable(False, False)

tk.Label(root, text="Subnet:", font=("Arial", 11)).pack(pady=5)

subnet = tk.Entry(root, width=20, font=("Arial", 14), justify="center")
subnet.pack(pady=5)
subnet.insert(0, get_subnet())

start_btn = tk.Button(root, text="Scan", font=("Arial", 14), command=scan)
start_btn.pack(pady=5)

only_online = tk.BooleanVar(value=True)
tk.Checkbutton(root, text="Show only online hosts", variable=only_online, font=("Arial", 10)).pack(pady=2)

current = tk.StringVar(value="")
tk.Label(root, textvariable=current, font=("Arial", 10), fg="yellow", bg="black").pack(fill="x")

frame = tk.Frame(root)
frame.pack(pady=5)

cols = ("IP", "Status")
results = ttk.Treeview(frame, columns=cols, show="headings", height=20)
results.heading("IP", text="IP Address")
results.heading("Status", text="Status")
results.column("IP", width=150)
results.column("Status", width=80)
results.pack(side="left")

scroll = tk.Scrollbar(frame, orient="vertical", command=results.yview)
scroll.pack(side="right", fill="y")
results.configure(yscrollcommand=scroll.set)

status = tk.StringVar(value="Ready")
tk.Label(root, textvariable=status, font=("Arial", 10)).pack(pady=5)

root.mainloop()
