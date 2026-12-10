"""
launcher.py
Giao diện khởi chạy nhanh (Launcher) cho hệ thống Blackjack Real-time Vision.
"""

import os
import subprocess
import sys
import tkinter as tk
import webbrowser
from tkinter import messagebox


def get_project_root() -> str:
    if getattr(sys, "frozen", False):
        return os.path.abspath(os.path.join(os.path.dirname(sys.executable), ".."))
    return os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))


PROJECT_ROOT = get_project_root()


def open_web_game(status_lbl: tk.Label):
    web_path = os.path.join(PROJECT_ROOT, "web_game", "blackjack", "index.html")
    if not os.path.exists(web_path):
        messagebox.showerror("Lỗi", f"Không tìm thấy trang web:\n{web_path}")
        return
    webbrowser.open(f"file:///{web_path.replace(os.sep, '/')}")
    status_lbl.config(text="Đã mở bàn chơi Blackjack trên trình duyệt.", fg="#34d399")


def open_desktop_vision(status_lbl: tk.Label):
    main_py = os.path.join(PROJECT_ROOT, "src", "main.py")
    if not os.path.exists(main_py):
        messagebox.showerror("Lỗi", f"Không tìm thấy ứng dụng:\n{main_py}")
        return

    # Ưu tiên pythonw.exe để không hiện cửa sổ console đen
    candidates = [
        r"C:\Users\tuanb\AppData\Local\Programs\Python\Python313\pythonw.exe",
        r"C:\Users\tuanb\AppData\Local\Programs\Python\Python313\python.exe",
        "pythonw",
        "python",
        "pyw",
        "py",
    ]
    creation_flags = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)

    for py_cmd in candidates:
        try:
            subprocess.Popen(
                [py_cmd, main_py],
                cwd=PROJECT_ROOT,
                creationflags=creation_flags,
            )
            status_lbl.config(text="Đang khởi chạy Real-time Vision...", fg="#38bdf8")
            return
        except FileNotFoundError:
            continue
    messagebox.showerror("Lỗi", "Không tìm thấy trình thông dịch Python trên máy!")


def main():
    root = tk.Tk()
    root.title("Blackjack Real-time Vision")
    w, h = 560, 330
    sw = root.winfo_screenwidth()
    sh = root.winfo_screenheight()
    root.geometry(f"{w}x{h}+{(sw - w) // 2}+{(sh - h) // 2}")
    root.resizable(False, False)
    root.configure(bg="#0b1120")

    card = tk.Frame(root, bg="#111827", highlightbackground="#1e293b", highlightthickness=1, padx=28, pady=24)
    card.pack(fill=tk.BOTH, expand=True, padx=18, pady=18)

    tk.Label(
        card,
        text="BLACKJACK REAL-TIME VISION",
        bg="#111827",
        fg="#f5b927",
        font=("Segoe UI", 16, "bold"),
    ).pack(pady=(4, 4))

    tk.Label(
        card,
        text="Hệ thống nhận diện bài & tư vấn chiến thuật 30 FPS",
        bg="#111827",
        fg="#94a3b8",
        font=("Segoe UI", 9),
    ).pack(pady=(0, 20))

    status_lbl = tk.Label(
        card,
        text="Sẵn sàng khởi động",
        bg="#111827",
        fg="#64748b",
        font=("Segoe UI", 9, "italic"),
    )

    tk.Button(
        card,
        text="MỞ TRANG WEB (BLACKJACK)",
        command=lambda: open_web_game(status_lbl),
        bg="#10b981",
        fg="#052e16",
        activebackground="#34d399",
        font=("Segoe UI", 11, "bold"),
        pady=12,
        relief=tk.FLAT,
        cursor="hand2",
    ).pack(fill=tk.X, padx=12, pady=(0, 12))

    tk.Button(
        card,
        text="MỞ MÀN HÌNH DESKTOP (REAL-TIME VISION)",
        command=lambda: open_desktop_vision(status_lbl),
        bg="#0284c7",
        fg="#ffffff",
        activebackground="#0ea5e9",
        font=("Segoe UI", 11, "bold"),
        pady=12,
        relief=tk.FLAT,
        cursor="hand2",
    ).pack(fill=tk.X, padx=12, pady=(0, 14))

    status_lbl.pack()
    root.mainloop()


if __name__ == "__main__":
    main()
