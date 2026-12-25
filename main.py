"""
Win11 After Boot - Entry Point
"""

import ctypes
import os
import subprocess
import sys


def ensure_admin() -> None:
    """Trên Windows, tự động yêu cầu quyền Administrator (UAC) nếu chưa có."""
    if os.name != "nt" or os.environ.get("WIN11AFTERBOOT_NO_ELEVATE") == "1":
        return

    try:
        is_admin = ctypes.windll.shell32.IsUserAnAdmin() != 0
    except Exception:
        return

    if is_admin:
        return

    if getattr(sys, "frozen", False):
        params = subprocess.list2cmdline(sys.argv[1:]) if len(sys.argv) > 1 else ""
    else:
        script = os.path.abspath(__file__)
        params = subprocess.list2cmdline([script] + sys.argv[1:])

    ret = ctypes.windll.shell32.ShellExecuteW(
        None,
        "runas",
        sys.executable,
        params,
        None,
        1,  # SW_SHOWNORMAL
    )
    if ret > 32:
        sys.exit(0)


ensure_admin()

# Đảm bảo có thể chạy từ bất kỳ thư mục nào
if getattr(sys, "frozen", False):
    # Đang chạy từ PyInstaller bundle
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

sys.path.insert(0, BASE_DIR)

from app.ui.main_window import MainWindow


def main():
    app = MainWindow()
    app.mainloop()


if __name__ == "__main__":
    main()
