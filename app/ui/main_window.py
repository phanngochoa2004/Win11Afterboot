"""
Main Window — Giao diện hiện đại Windows 11 Fluent, phân tab gọn gàng,
hỗ trợ lọc danh mục, tải song song, cài đặt im lặng & quản lý quyền Admin.
"""

import os
import subprocess
import threading
from tkinter import messagebox
from typing import Dict
import customtkinter as ctk

from .styles import (
    BG_PRIMARY, BG_SECONDARY, BG_CARD, BG_INPUT,
    BG_PILL, BG_PILL_HOVER,
    ACCENT, ACCENT_HOVER, ACCENT_SOFT,
    TEXT_PRIMARY, TEXT_SECONDARY, TEXT_MUTED,
    BORDER, DIVIDER, SUCCESS, ERROR, WARNING,
    BTN_PRIMARY, BTN_PRIMARY_HOVER,
    BTN_SECONDARY, BTN_SECONDARY_HOVER,
    SCROLLBAR, FONTS, SIZES, PADDING, resolve_fonts,
)
from .app_card import AppCard, ProgressRow
from .settings_panel import SettingsPanel
from ..core.app_registry import APPS, CATEGORIES
from ..core.downloader import DownloadTask, DownloadManager
from ..core.installer import InstallerRunner, is_admin
from .. import __version__


TAB_APPS     = "📦 Ứng dụng"
TAB_PROGRESS = "📊 Tiến trình"
TAB_SETTINGS = "⚙️ Hệ thống"


class MainWindow(ctk.CTk):
    """Cửa sổ chính Win11 After Boot"""

    def __init__(self):
        super().__init__()
        resolve_fonts()

        # Light mode mặc định
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")

        self._dark_mode = False
        self._theme_animating = False
        self._active_category = "ALL"
        self._cards: Dict[str, AppCard] = {}
        self._filter_buttons: Dict[str, ctk.CTkButton] = {}
        self._progress_rows: Dict[str, ProgressRow] = {}
        self._download_manager = DownloadManager(max_concurrent=2)
        self._installer = InstallerRunner(
            on_start=self._on_install_start,
            on_complete=self._on_install_complete,
            on_error=self._on_install_error,
        )
        self._is_running = False
        self._cancel_event = threading.Event()

        self._setup_window()
        self._build_ui()
        self._refresh_selection_summary()

    # =========================================================================
    # Window setup
    # =========================================================================

    def _setup_window(self):
        self.title(f"Win11 After Boot v{__version__}")
        w, h = SIZES["window_width"], SIZES["window_height"]
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        self.geometry(f"{w}x{h}+{(sw - w) // 2}+{(sh - h) // 2}")
        self.minsize(920, 620)
        self.configure(fg_color=BG_PRIMARY)

    # =========================================================================
    # Build UI
    # =========================================================================

    def _build_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)  # Main tab content area

        self._build_header()  # row 0 + row 1 divider
        self._build_content() # row 2
        self._build_footer()  # row 3 divider + row 4 action bar

    # ─── Header ──────────────────────────────────────────────────────────────

    def _build_header(self):
        header = ctk.CTkFrame(
            self,
            fg_color=BG_SECONDARY,
            corner_radius=0,
            height=SIZES["header_height"],
        )
        header.grid(row=0, column=0, sticky="ew")
        header.grid_propagate(False)
        header.grid_columnconfigure(1, weight=1)

        # Left: Brand + Version pill
        brand = ctk.CTkFrame(header, fg_color="transparent")
        brand.grid(row=0, column=0, padx=(PADDING["xl"], PADDING["md"]), pady=12, sticky="w")

        logo = ctk.CTkFrame(
            brand, width=38, height=38, corner_radius=10,
            fg_color=ACCENT,
        )
        logo.pack(side="left", padx=(0, 10))
        logo.pack_propagate(False)
        ctk.CTkLabel(
            logo, text="🚀", font=FONTS["icon"], text_color="#FFFFFF",
        ).place(relx=0.5, rely=0.5, anchor="center")

        title_wrap = ctk.CTkFrame(brand, fg_color="transparent")
        title_wrap.pack(side="left")

        title_row = ctk.CTkFrame(title_wrap, fg_color="transparent")
        title_row.pack(anchor="w")

        ctk.CTkLabel(
            title_row,
            text="Win11 After Boot",
            font=FONTS["title"],
            text_color=TEXT_PRIMARY,
        ).pack(side="left")

        ctk.CTkLabel(
            title_row,
            text=f"v{__version__}",
            font=FONTS["badge"],
            text_color=ACCENT,
            fg_color=ACCENT_SOFT,
            corner_radius=6,
            padx=7,
            pady=2,
        ).pack(side="left", padx=(8, 0))

        # Center: Segmented Tab Switcher
        self.tab_switcher = ctk.CTkSegmentedButton(
            header,
            values=[TAB_APPS, TAB_PROGRESS, TAB_SETTINGS],
            command=self._on_tab_change,
            font=FONTS["button_small"],
            height=34,
            corner_radius=9,
            fg_color=BG_INPUT,
            selected_color=ACCENT_SOFT,
            selected_hover_color=ACCENT_SOFT,
            unselected_color=BG_INPUT,
            unselected_hover_color=BG_PILL,
            text_color=TEXT_PRIMARY,
        )
        self.tab_switcher.set(TAB_APPS)
        self.tab_switcher.grid(row=0, column=1, pady=12)

        # Right: Admin badge + Theme switch
        ctrl = ctk.CTkFrame(header, fg_color="transparent")
        ctrl.grid(row=0, column=2, padx=(PADDING["md"], PADDING["xl"]), pady=12, sticky="e")

        admin_ok = is_admin()
        ctk.CTkLabel(
            ctrl,
            text="🛡️ Admin" if admin_ok else "👤 User",
            font=FONTS["badge"],
            text_color=SUCCESS if admin_ok else TEXT_SECONDARY,
            fg_color=BG_INPUT,
            corner_radius=7,
            padx=9,
            pady=4,
        ).pack(side="left", padx=(0, 12))

        self.theme_switch = ctk.CTkSwitch(
            ctrl,
            text="☀️ Light",
            font=FONTS["small"],
            text_color=TEXT_SECONDARY,
            command=self._toggle_theme,
            width=42,
            fg_color=BORDER,
            progress_color=ACCENT,
            button_color=ACCENT,
            button_hover_color=ACCENT_HOVER,
        )
        self.theme_switch.pack(side="left")

        # Hairline divider
        ctk.CTkFrame(self, height=1, fg_color=DIVIDER, corner_radius=0).grid(
            row=1, column=0, sticky="ew"
        )

    # ─── Main Tab Views ──────────────────────────────────────────────────────

    def _build_content(self):
        self.content_container = ctk.CTkFrame(self, fg_color=BG_PRIMARY, corner_radius=0)
        self.content_container.grid(row=2, column=0, sticky="nsew")
        self.content_container.grid_columnconfigure(0, weight=1)
        self.content_container.grid_rowconfigure(0, weight=1)

        self._tab_frames: Dict[str, ctk.CTkFrame] = {}

        self._build_apps_tab()
        self._build_progress_tab()
        self._build_settings_tab()

        self._show_tab(TAB_APPS)

    def _show_tab(self, tab_name: str):
        self.tab_switcher.set(tab_name)
        for name, frame in self._tab_frames.items():
            if name == tab_name:
                frame.grid(row=0, column=0, sticky="nsew")
            else:
                frame.grid_remove()

    def _on_tab_change(self, tab_name: str):
        self._show_tab(tab_name)

    # ─── Tab 1: Apps ─────────────────────────────────────────────────────────

    def _build_apps_tab(self):
        tab = ctk.CTkFrame(self.content_container, fg_color=BG_PRIMARY, corner_radius=0)
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(1, weight=1)
        self._tab_frames[TAB_APPS] = tab

        # Filter + Quick Select Bar
        toolbar = ctk.CTkFrame(tab, fg_color="transparent")
        toolbar.grid(
            row=0, column=0, sticky="ew",
            padx=PADDING["xl"], pady=(PADDING["md"], PADDING["sm"]),
        )
        toolbar.grid_columnconfigure(0, weight=1)

        pills_wrap = ctk.CTkFrame(toolbar, fg_color="transparent")
        pills_wrap.grid(row=0, column=0, sticky="w")

        filter_items = [("ALL", f"Tất cả ({len(APPS)})")]
        for cat_key, info in CATEGORIES.items():
            cnt = sum(1 for a in APPS if a.get("category") == cat_key)
            if cnt > 0:
                filter_items.append((cat_key, f"{info['label']} ({cnt})"))

        for cat_key, label in filter_items:
            btn = ctk.CTkButton(
                pills_wrap,
                text=label,
                font=FONTS["small"],
                height=28,
                width=0,
                corner_radius=14,
                fg_color=ACCENT if cat_key == "ALL" else BG_PILL,
                hover_color=ACCENT_HOVER if cat_key == "ALL" else BG_PILL_HOVER,
                text_color="#FFFFFF" if cat_key == "ALL" else TEXT_PRIMARY,
                command=lambda k=cat_key: self._set_category_filter(k),
            )
            btn.pack(side="left", padx=(0, 6))
            self._filter_buttons[cat_key] = btn

        actions = ctk.CTkFrame(toolbar, fg_color="transparent")
        actions.grid(row=0, column=1, sticky="e")

        ctk.CTkButton(
            actions,
            text="✅ Chọn tất cả",
            font=FONTS["small"],
            height=28,
            width=108,
            fg_color=BTN_SECONDARY,
            hover_color=BTN_SECONDARY_HOVER,
            text_color=TEXT_PRIMARY,
            corner_radius=8,
            command=self._select_all,
        ).pack(side="left", padx=(0, 6))

        ctk.CTkButton(
            actions,
            text="⬜ Bỏ chọn",
            font=FONTS["small"],
            height=28,
            width=92,
            fg_color=BTN_SECONDARY,
            hover_color=BTN_SECONDARY_HOVER,
            text_color=TEXT_PRIMARY,
            corner_radius=8,
            command=self._deselect_all,
        ).pack(side="left")

        # Scrollable 3-column card grid
        self.apps_scroll = ctk.CTkScrollableFrame(
            tab,
            fg_color=BG_PRIMARY,
            corner_radius=0,
            scrollbar_fg_color=BG_PRIMARY,
            scrollbar_button_color=SCROLLBAR,
            scrollbar_button_hover_color=ACCENT,
        )
        self.apps_scroll.grid(row=1, column=0, sticky="nsew", padx=(PADDING["xl"] - 6, PADDING["xl"] - 6))
        for c in range(3):
            self.apps_scroll.grid_columnconfigure(c, weight=1, uniform="app_card")

        for app in APPS:
            card = AppCard(self.apps_scroll, app_data=app, on_toggle=self._on_card_toggle)
            self._cards[app["id"]] = card

        self._render_cards_grid()

    def _set_category_filter(self, cat_key: str):
        self._active_category = cat_key
        for k, btn in self._filter_buttons.items():
            active = (k == cat_key)
            btn.configure(
                fg_color=ACCENT if active else BG_PILL,
                hover_color=ACCENT_HOVER if active else BG_PILL_HOVER,
                text_color="#FFFFFF" if active else TEXT_PRIMARY,
            )
        self._render_cards_grid()

    def _render_cards_grid(self):
        for card in self._cards.values():
            card.grid_forget()

        visible_apps = [
            app for app in APPS
            if self._active_category == "ALL" or app.get("category") == self._active_category
        ]
        cols = 3
        for i, app in enumerate(visible_apps):
            r, c = i // cols, i % cols
            self._cards[app["id"]].grid(
                row=r, column=c,
                padx=6, pady=6,
                sticky="nsew",
            )

    # ─── Tab 2: Progress ─────────────────────────────────────────────────────

    def _build_progress_tab(self):
        tab = ctk.CTkFrame(self.content_container, fg_color=BG_PRIMARY, corner_radius=0)
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(1, weight=1)
        self._tab_frames[TAB_PROGRESS] = tab

        top = ctk.CTkFrame(tab, fg_color="transparent")
        top.grid(
            row=0, column=0, sticky="ew",
            padx=PADDING["xl"], pady=(PADDING["md"], PADDING["sm"]),
        )
        top.grid_columnconfigure(0, weight=1)

        self.progress_header_label = ctk.CTkLabel(
            top,
            text="Tiến trình tải & cài đặt",
            font=FONTS["heading"],
            text_color=TEXT_PRIMARY,
            anchor="w",
        )
        self.progress_header_label.grid(row=0, column=0, sticky="w")

        self.cancel_btn = ctk.CTkButton(
            top,
            text="⛔ Hủy tất cả",
            font=FONTS["button_small"],
            height=30,
            width=112,
            fg_color=ERROR,
            hover_color="#B91C1C",
            text_color="#FFFFFF",
            corner_radius=8,
            command=self._cancel_all,
            state="disabled",
        )
        self.cancel_btn.grid(row=0, column=1, sticky="e")

        self.progress_scroll = ctk.CTkScrollableFrame(
            tab,
            fg_color=BG_PRIMARY,
            corner_radius=0,
            scrollbar_fg_color=BG_PRIMARY,
            scrollbar_button_color=SCROLLBAR,
            scrollbar_button_hover_color=ACCENT,
        )
        self.progress_scroll.grid(
            row=1, column=0, sticky="nsew",
            padx=PADDING["xl"], pady=(0, PADDING["md"]),
        )
        self.progress_scroll.grid_columnconfigure(0, weight=1)

        self.progress_placeholder = ctk.CTkFrame(
            self.progress_scroll,
            fg_color=BG_CARD,
            border_width=1,
            border_color=BORDER,
            corner_radius=12,
        )
        self.progress_placeholder.grid(row=0, column=0, sticky="ew", pady=PADDING["md"])

        ctk.CTkLabel(
            self.progress_placeholder,
            text="📦  Chưa có tác vụ nào đang chạy",
            font=FONTS["subheading"],
            text_color=TEXT_PRIMARY,
        ).pack(pady=(PADDING["xl"], 4))
        ctk.CTkLabel(
            self.progress_placeholder,
            text="Chọn phần mềm ở tab 「Ứng dụng」 rồi nhấn 「Tải & Cài đặt」 để bắt đầu.",
            font=FONTS["body"],
            text_color=TEXT_SECONDARY,
        ).pack(pady=(0, PADDING["xl"]))

    # ─── Tab 3: Settings ─────────────────────────────────────────────────────

    def _build_settings_tab(self):
        tab = ctk.CTkFrame(self.content_container, fg_color=BG_PRIMARY, corner_radius=0)
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(0, weight=1)
        self._tab_frames[TAB_SETTINGS] = tab

        scroll = ctk.CTkScrollableFrame(
            tab,
            fg_color=BG_PRIMARY,
            corner_radius=0,
            scrollbar_fg_color=BG_PRIMARY,
            scrollbar_button_color=SCROLLBAR,
            scrollbar_button_hover_color=ACCENT,
        )
        scroll.grid(row=0, column=0, sticky="nsew", padx=PADDING["xl"], pady=PADDING["md"])
        scroll.grid_columnconfigure(0, weight=1)

        self.settings_panel = SettingsPanel(scroll)
        self.settings_panel.grid(row=0, column=0, sticky="ew")

    # ─── Sticky Bottom Action Bar ────────────────────────────────────────────

    def _build_footer(self):
        ctk.CTkFrame(self, height=1, fg_color=DIVIDER, corner_radius=0).grid(
            row=3, column=0, sticky="ew"
        )

        footer = ctk.CTkFrame(
            self,
            fg_color=BG_SECONDARY,
            height=SIZES["footer_height"],
            corner_radius=0,
        )
        footer.grid(row=4, column=0, sticky="ew")
        footer.grid_propagate(False)
        footer.grid_columnconfigure(0, weight=1)

        # Left summary
        left = ctk.CTkFrame(footer, fg_color="transparent")
        left.grid(row=0, column=0, padx=PADDING["xl"], pady=12, sticky="w")

        self.count_label = ctk.CTkLabel(
            left,
            text="",
            font=FONTS["body_bold"],
            text_color=TEXT_PRIMARY,
        )
        self.count_label.pack(anchor="w")

        ctk.CTkLabel(
            left,
            text="Tải trực tiếp từ nguồn chính thức  •  Cài đặt im lặng tự động",
            font=FONTS["small"],
            text_color=TEXT_MUTED,
        ).pack(anchor="w")

        # Right action buttons
        right = ctk.CTkFrame(footer, fg_color="transparent")
        right.grid(row=0, column=1, padx=PADDING["xl"], pady=12, sticky="e")

        self.open_folder_btn = ctk.CTkButton(
            right,
            text="📁 Thư mục tải",
            font=FONTS["button_small"],
            height=SIZES["button_height"],
            width=130,
            fg_color=BTN_SECONDARY,
            hover_color=BTN_SECONDARY_HOVER,
            text_color=TEXT_PRIMARY,
            corner_radius=9,
            command=self._open_folder,
        )
        self.open_folder_btn.pack(side="left", padx=(0, 10))

        self.install_btn = ctk.CTkButton(
            right,
            text="⬇️  Tải & Cài đặt",
            font=FONTS["button"],
            height=SIZES["button_height"],
            width=185,
            fg_color=BTN_PRIMARY,
            hover_color=BTN_PRIMARY_HOVER,
            text_color="#FFFFFF",
            corner_radius=9,
            command=self._start_download,
        )
        self.install_btn.pack(side="left")

    # =========================================================================
    # Events
    # =========================================================================

    def _refresh_selection_summary(self):
        n = sum(1 for c in self._cards.values() if c.is_selected())
        total = len(self._cards)
        self.count_label.configure(text=f"Đã chọn {n} / {total} phần mềm")
        if not self._is_running:
            self.install_btn.configure(text=f"⬇️  Tải & Cài đặt ({n})")

    def _on_card_toggle(self, app_id: str, selected: bool):
        self._refresh_selection_summary()

    def _select_all(self):
        for app in APPS:
            if self._active_category == "ALL" or app.get("category") == self._active_category:
                self._cards[app["id"]].set_selected(True)
        self._refresh_selection_summary()

    def _deselect_all(self):
        for app in APPS:
            if self._active_category == "ALL" or app.get("category") == self._active_category:
                self._cards[app["id"]].set_selected(False)
        self._refresh_selection_summary()

    def _toggle_theme(self):
        """Chuyển Light/Dark mượt mà: để switch trượt xong rồi cross-fade nhẹ tránh giật khựng"""
        if self._theme_animating:
            return
        self._theme_animating = True

        target_dark = bool(self.theme_switch.get())
        self._dark_mode = target_dark
        self.theme_switch.configure(
            text="🌙 Dark" if target_dark else "☀️ Light"
        )

        # Bước 1: Chờ 90ms cho animation trượt của CTkSwitch hoàn tất mượt mà,
        # đồng thời fade-out nhẹ cửa sổ (1.0 -> 0.84) qua DWM để không bị nháy gắt.
        fade_out_steps = [0.96, 0.91, 0.87, 0.84]
        fade_in_steps  = [0.88, 0.93, 0.97, 1.00]

        def set_alpha(val: float):
            try:
                self.attributes("-alpha", val)
            except Exception:
                pass

        def step_fade_out(idx: int = 0):
            if idx < len(fade_out_steps):
                set_alpha(fade_out_steps[idx])
                self.after(16, lambda: step_fade_out(idx + 1))
            else:
                # Bước 2: Đổi appearance mode trong 1 frame khi opacity đang dịu
                ctk.set_appearance_mode("dark" if target_dark else "light")
                self.update_idletasks()
                self.after(16, lambda: step_fade_in(0))

        def step_fade_in(idx: int = 0):
            if idx < len(fade_in_steps):
                set_alpha(fade_in_steps[idx])
                self.after(18, lambda: step_fade_in(idx + 1))
            else:
                set_alpha(1.0)
                self._theme_animating = False

        self.after(90, lambda: step_fade_out(0))

    # ─── Download & Install ───────────────────────────────────────────────────

    def _start_download(self):
        selected = [app for app in APPS if self._cards[app["id"]].is_selected()]

        if not selected:
            messagebox.showwarning(
                "Chưa chọn phần mềm",
                "Vui lòng chọn ít nhất một phần mềm để tải và cài đặt!",
            )
            return
        if self._is_running:
            self._show_tab(TAB_PROGRESS)
            return

        self._is_running = True
        self._cancel_event.clear()
        self.install_btn.configure(state="disabled", text="⏳ Đang xử lý...")
        self.cancel_btn.configure(state="normal")
        self.progress_placeholder.grid_remove()
        self.progress_header_label.configure(
            text=f"Đang tải & cài đặt ({len(selected)} phần mềm)"
        )

        for row in self._progress_rows.values():
            row.destroy()
        self._progress_rows.clear()
        self._download_manager.clear()

        for i, app in enumerate(selected):
            row = ProgressRow(self.progress_scroll, app_data=app)
            row.grid(row=i, column=0, sticky="ew", pady=(0, 8))
            self._progress_rows[app["id"]] = row

        # Chuyển ngay sang tab Tiến trình để theo dõi trực quan
        self._show_tab(TAB_PROGRESS)

        # Tạo download tasks
        for app in selected:
            url, filename = app["url"], app["filename"]
            url_resolver = None
            selected_ver = ""

            if app.get("has_version_select"):
                selected_ver = self._cards[app["id"]].get_version()
                url = url.replace("{version}", selected_ver)
                safe_ver = selected_ver.replace(" ", "-")
                filename = filename.replace("{version}", safe_ver)

            if callable(app.get("url_resolver")):
                resolver_fn = app["url_resolver"]
                url_resolver = lambda fn=resolver_fn, v=selected_ver: fn(v)

            task = DownloadTask(
                app_id=app["id"],
                name=app["name"],
                url=url,
                filename=filename,
                on_progress=self._on_dl_progress,
                on_complete=self._on_dl_complete,
                on_error=self._on_dl_error,
                url_resolver=url_resolver,
            )
            self._download_manager.add_task(task)

        threading.Thread(
            target=self._run_all, args=(selected,), daemon=True
        ).start()

    def _run_all(self, selected):
        """Tải song song → cài đặt tuần tự (tự xử lý WSL cho Docker và quyền Admin)"""
        threads = self._download_manager.start_all()
        for t in threads:
            t.join()

        if self._cancel_event.is_set():
            return

        for app in selected:
            if self._cancel_event.is_set():
                return

            task = self._download_manager.get_task(app["id"])
            if not (task and task.status == "completed" and task.file_path):
                continue

            app_id = app["id"]

            # WSL pre-install nếu phần mềm yêu cầu (VD: Docker Desktop)
            if app.get("requires_wsl"):
                self.after(0, lambda a=app_id: self._set_row_status(a, "wsl"))
                try:
                    subprocess.run(
                        ["wsl", "--install", "--no-launch"],
                        timeout=180,
                        capture_output=True,
                    )
                except Exception:
                    pass

            if self._cancel_event.is_set():
                return

            self.after(0, lambda a=app_id: self._set_row_status(a, "installing"))
            self._installer.run_sync(
                app_id=app_id,
                file_path=task.file_path,
                install_args=app.get("install_args", []),
                requires_admin=app.get("requires_admin", True),
            )

        if not self._cancel_event.is_set():
            self.after(0, self._on_all_done)

    def _set_row_status(self, app_id: str, status: str):
        row = self._progress_rows.get(app_id)
        if not row:
            return
        if status == "wsl":
            row.set_status_wsl()
        elif status == "installing":
            row.set_status_installing()

    # ─── Callbacks (background → UI thread) ──────────────────────────────────

    def _on_dl_progress(self, app_id, progress, downloaded, total, speed):
        self.after(
            0,
            lambda: self._update_row_progress(app_id, progress, downloaded, total, speed),
        )

    def _update_row_progress(self, app_id, progress, downloaded, total, speed):
        if self._cancel_event.is_set():
            return
        row = self._progress_rows.get(app_id)
        if row:
            row.set_status_downloading()
            row.update_progress(progress, downloaded, total, speed)

    def _on_dl_complete(self, app_id, file_path):
        def update():
            if self._cancel_event.is_set():
                return
            row = self._progress_rows.get(app_id)
            if row:
                row.update_progress(1.0, 0, 0, 0)
        self.after(0, update)

    def _on_dl_error(self, app_id, message):
        def update():
            row = self._progress_rows.get(app_id)
            if row:
                row.set_status_error(f"Tải thất bại: {message}")
        self.after(0, update)

    def _on_install_start(self, app_id):
        self.after(0, lambda: self._set_row_status(app_id, "installing"))

    def _on_install_complete(self, app_id, needs_reboot):
        def update():
            row = self._progress_rows.get(app_id)
            if row:
                row.set_status_complete(needs_reboot=needs_reboot)
        self.after(0, update)

    def _on_install_error(self, app_id, message):
        def update():
            row = self._progress_rows.get(app_id)
            if row:
                row.set_status_error(f"Cài đặt thất bại: {message}")
        self.after(0, update)

    def _on_all_done(self):
        self._is_running = False
        self.install_btn.configure(state="normal")
        self.cancel_btn.configure(state="disabled")
        self.progress_header_label.configure(text="Hoàn tất tải & cài đặt")
        self._refresh_selection_summary()
        messagebox.showinfo(
            "Hoàn thành!",
            "Đã tải và cài đặt xong tất cả phần mềm được chọn.\n\n"
            "Một số phần mềm có thể yêu cầu khởi động lại máy tính.",
        )

    def _cancel_all(self):
        if messagebox.askyesno(
            "Xác nhận hủy",
            "Bạn muốn hủy tất cả quá trình đang chạy?",
        ):
            self._cancel_event.set()
            self._download_manager.cancel_all()
            for row in self._progress_rows.values():
                row.set_status_cancelled()
            self._is_running = False
            self.install_btn.configure(state="normal")
            self.cancel_btn.configure(state="disabled")
            self.progress_header_label.configure(text="Đã hủy tiến trình")
            self._refresh_selection_summary()

    def _open_folder(self):
        from ..core.downloader import get_download_dir
        os.startfile(str(get_download_dir()))
