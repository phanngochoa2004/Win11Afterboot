"""
App Registry - Danh sách tất cả ứng dụng có thể tải và cài đặt
"""

import json
import re
import urllib.request

PYTHON_VERSIONS = ["3.14.11", "3.13.17", "3.12.10", "3.11.9", "3.10.11"]
NODE_VERSIONS = ["v26.15.1", "v24.24.0", "v22.24.0", "v20.20.2"]
ANTIGRAVITY_EDITIONS = ["Antigravity App", "Antigravity IDE"]

_USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"

ANTIGRAVITY_FALLBACK_URLS = {
    "Antigravity App": (
        "https://storage.googleapis.com/antigravity-public/antigravity-hub/"
        "2.42.0-6194469217894400/windows-x64/Antigravity-x64.exe"
    ),
    "Antigravity IDE": (
        "https://edgedl.me.gvt1.com/edgedl/release2/j0qc3/antigravity/stable/"
        "2.10.0-5643617398816768/windows-x64/Antigravity%20IDE.exe"
    ),
}

GIT_FALLBACK_URL = (
    "https://github.com/git-for-windows/git/releases/download/"
    "v2.56.1.windows.2/Git-2.56.1.2-64-bit.exe"
)
WINRAR_FALLBACK_URL = (
    "https://www.win-rar.com/fileadmin/winrar-versions/winrar/winrar-x64-730.exe"
)


def resolve_antigravity_url(edition: str = "Antigravity App") -> str:
    """
    Lấy link tải Windows x64 mới nhất từ trang chính thức antigravity.google/download/.
    Nếu không lấy được sẽ tự động fallback về link trực tiếp đã xác minh.
    """
    fallback = ANTIGRAVITY_FALLBACK_URLS.get(
        edition, ANTIGRAVITY_FALLBACK_URLS["Antigravity App"]
    )
    try:
        req = urllib.request.Request(
            "https://antigravity.google/download/",
            headers={"User-Agent": _USER_AGENT},
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            html = resp.read().decode("utf-8", errors="ignore")

        if edition == "Antigravity IDE":
            pattern = r'https://[^\s"\'<>]+/windows-x64/Antigravity(?:%20|\s)IDE\.exe'
        else:
            pattern = r'https://[^\s"\'<>]+/windows-x64/Antigravity-x64\.exe'

        match = re.search(pattern, html)
        if match:
            return match.group(0).replace(" ", "%20")
    except Exception:
        pass
    return fallback


def resolve_git_latest_url(_: str = "") -> str:
    """Lấy link tải Git for Windows 64-bit mới nhất từ GitHub Releases API."""
    try:
        req = urllib.request.Request(
            "https://api.github.com/repos/git-for-windows/git/releases/latest",
            headers={"User-Agent": _USER_AGENT},
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8", errors="ignore"))
        for asset in data.get("assets", []):
            name = asset.get("name", "")
            if name.startswith("Git-") and name.endswith("-64-bit.exe"):
                return asset["browser_download_url"]
    except Exception:
        pass
    return GIT_FALLBACK_URL


def resolve_winrar_latest_url(_: str = "") -> str:
    """Lấy link tải WinRAR x64 mới nhất từ trang chính thức win-rar.com."""
    try:
        req = urllib.request.Request(
            "https://www.win-rar.com/download.html",
            headers={"User-Agent": _USER_AGENT},
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            html = resp.read().decode("utf-8", errors="ignore")
        matches = re.findall(r'winrar-x64-(\d+)\.exe', html)
        if matches:
            latest = max(matches, key=int)
            return f"https://www.win-rar.com/fileadmin/winrar-versions/winrar/winrar-x64-{latest}.exe"
    except Exception:
        pass
    return WINRAR_FALLBACK_URL


APPS = [
    {
        "id": "chrome",
        "name": "Google Chrome",
        "description": "Trình duyệt web nhanh, bảo mật (64-bit MSI)",
        "category": "Browser",
        "size": "~170 MB",
        "icon_char": "🌐",
        "color": "#4285F4",
        # Dùng Enterprise MSI chính thức để cài silent ổn định trên Win11
        "url": "https://dl.google.com/dl/chrome/install/googlechromestandaloneenterprise64.msi",
        "filename": "GoogleChromeStandaloneEnterprise64.msi",
        "install_args": ["/qn", "/norestart"],
        "requires_admin": True,
        "checked_default": False,
    },
    {
        "id": "vscode",
        "name": "VS Code",
        "description": "Code editor mạnh mẽ, nhẹ (System x64)",
        "category": "Development",
        "size": "~250 MB",
        "icon_char": "💻",
        "color": "#007ACC",
        # Dùng System Installer (win32-x64) để tương thích khi chạy quyền Admin
        "url": "https://code.visualstudio.com/sha/download?build=stable&os=win32-x64",
        "filename": "VSCodeSetup-x64.exe",
        "install_args": [
            "/VERYSILENT",
            "/NORESTART",
            "/SUPPRESSMSGBOXES",
            "/MERGETASKS=!runcode,addcontextmenufiles,addcontextmenufolders,addtopath",
        ],
        "requires_admin": True,
        "checked_default": False,
    },
    {
        "id": "antigravity",
        "name": "Google Antigravity",
        "description": "Nền tảng AI Agent lập trình của Google",
        "category": "Development",
        "size": "~190 MB",
        "icon_char": "🚀",
        "color": "#6366F1",
        "url": ANTIGRAVITY_FALLBACK_URLS["Antigravity App"],
        "url_resolver": resolve_antigravity_url,
        "filename": "Antigravity-{version}-x64.exe",
        "install_args": ["/SP-", "/VERYSILENT", "/NORESTART"],
        "has_version_select": True,
        "version_label": "Bản:",
        "versions": ANTIGRAVITY_EDITIONS,
        "default_version": "Antigravity App",
        "requires_admin": False,  # Cài theo user (%LOCALAPPDATA%\Programs)
        "checked_default": False,
    },
    {
        "id": "git",
        "name": "Git",
        "description": "Hệ thống quản lý mã nguồn phân tán",
        "category": "Development",
        "size": "~64 MB",
        "icon_char": "🔀",
        "color": "#F05032",
        "url": GIT_FALLBACK_URL,
        "url_resolver": resolve_git_latest_url,
        "filename": "Git-64-bit.exe",
        "install_args": ["/VERYSILENT", "/NORESTART"],
        "requires_admin": True,
        "checked_default": False,
    },
    {
        "id": "nodejs",
        "name": "Node.js",
        "description": "JavaScript runtime môi trường máy chủ",
        "category": "Development",
        "size": "~32 MB",
        "icon_char": "🟢",
        "color": "#339933",
        "url": "https://nodejs.org/dist/{version}/node-{version}-x64.msi",
        "filename": "node-{version}-x64.msi",
        "install_args": ["/qn", "/norestart"],
        "has_version_select": True,
        "versions": NODE_VERSIONS,
        "default_version": "v24.24.0",
        "requires_admin": True,
        "checked_default": False,
    },
    {
        "id": "python",
        "name": "Python",
        "description": "Ngôn ngữ lập trình đa năng",
        "category": "Development",
        "size": "~29 MB",
        "icon_char": "🐍",
        "color": "#3776AB",
        "url": "https://www.python.org/ftp/python/{version}/python-{version}-amd64.exe",
        "filename": "python-{version}-amd64.exe",
        "install_args": ["/quiet", "InstallAllUsers=1", "PrependPath=1"],
        "has_version_select": True,
        "versions": PYTHON_VERSIONS,
        "default_version": "3.13.17",
        "requires_admin": True,
        "checked_default": False,
    },
    {
        "id": "winrar",
        "name": "WinRAR",
        "description": "Phần mềm nén và giải nén file",
        "category": "Utilities",
        "size": "~4 MB",
        "icon_char": "📦",
        "color": "#8B5CF6",
        "url": WINRAR_FALLBACK_URL,
        "url_resolver": resolve_winrar_latest_url,
        "filename": "winrar-x64.exe",
        "install_args": ["/S"],
        "requires_admin": True,
        "checked_default": False,
    },
    {
        "id": "visual_studio",
        "name": "Visual Studio",
        "description": "IDE toàn năng của Microsoft",
        "category": "Development",
        "size": "~4 MB (online)",
        "icon_char": "🏗️",
        "color": "#5C2D91",
        "url": "https://aka.ms/vs/17/release/vs_community.exe",
        "filename": "VisualStudioSetup.exe",
        "install_args": ["--passive", "--norestart"],
        "requires_admin": True,
        "checked_default": False,
    },
    {
        "id": "docker",
        "name": "Docker Desktop",
        "description": "Nền tảng container hóa ứng dụng",
        "category": "Development",
        "size": "~590 MB",
        "icon_char": "🐋",
        "color": "#2496ED",
        "url": "https://desktop.docker.com/win/main/amd64/Docker%20Desktop%20Installer.exe",
        "filename": "DockerDesktopInstaller.exe",
        "install_args": ["install", "--quiet"],
        "requires_wsl": True,   # chạy `wsl --install` trước khi cài
        "requires_admin": True,
        "checked_default": False,
    },
    {
        "id": "zalo",
        "name": "Zalo",
        "description": "Nhắn tin, gọi điện miễn phí",
        "category": "Communication",
        "size": "~204 MB",
        "icon_char": "💬",
        "color": "#0068FF",
        "url": "https://zalo.me/download/zalo-pc",
        "filename": "ZaloSetup.exe",
        "install_args": ["/S"],
        "requires_admin": False,
        "checked_default": False,
    },
    {
        "id": "office365",
        "name": "Microsoft 365",
        "description": "Word, Excel, PowerPoint, Outlook",
        "category": "Office",
        "size": "~7 MB (online)",
        "icon_char": "📊",
        "color": "#D83B01",
        "url": "https://officecdn.microsoft.com/pr/wsus/setup.exe",
        "filename": "OfficeSetup.exe",
        "install_args": ["/configure", "https://aka.ms/fhlwingetconfig"],
        "requires_admin": True,
        "checked_default": False,
    },
]

CATEGORIES = {
    "Browser":       {"label": "Trình duyệt", "color": "#2563EB"},
    "Development":   {"label": "Phát triển",  "color": "#4F46E5"},
    "Utilities":     {"label": "Tiện ích",    "color": "#7C3AED"},
    "Communication": {"label": "Liên lạc",    "color": "#0284C7"},
    "Office":        {"label": "Văn phòng",   "color": "#EA580C"},
}
