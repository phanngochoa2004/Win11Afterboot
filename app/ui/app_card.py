"""
App Card Widget & Progress Row — Thiết kế hiện đại, cân đối cho Light/Dark mode
"""

import tkinter as tk
import customtkinter as ctk
from typing import Callable, Optional, Dict, Any

from ..core.app_registry import CATEGORIES
from .styles import (
    BG_CARD, BG_CARD_HOVER, BG_CARD_SELECTED, BG_INPUT,
    BORDER, BORDER_SELECTED,
    ACCENT, ACCENT_HOVER,
    TEXT_PRIMARY, TEXT_SECONDARY, TEXT_MUTED,
    SUCCESS, ERROR, WARNING,
    PROGRESS_BG, PROGRESS_FILL,
    BTN_SECONDARY, BTN_SECONDARY_HOVER,
    FONTS, SIZES, PADDING,
)


class AppCard(ctk.CTkFrame):
    """Card hiển thị thông tin ứng dụng với bố cục rõ ràng, cân đối"""

    def __init__(
        self,
        parent,
        app_data: Dict[str, Any],
        on_toggle: Optional[Callable] = None,
        **kwargs,
    ):
        self.app_data = app_data
        self.on_toggle = on_toggle
        self._selected = tk.BooleanVar(value=app_data.get("checked_default", False))
        self._version_var = tk.StringVar(value=app_data.get("default_version", ""))

        super().__init__(
            parent,
            height=SIZES["card_height"],
            corner_radius=SIZES["border_radius"],
            fg_color=BG_CARD_SELECTED if self._selected.get() else BG_CARD,
            border_width=2 if self._selected.get() else 1,
            border_color=BORDER_SELECTED if self._selected.get() else BORDER,
            **kwargs,
        )
        self.grid_propagate(False)
        self._build_ui()
        self._bind_click()

    def _build_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)  # Description area stretches, footer stays aligned

        app = self.app_data
        cat_key = app.get("category", "")
        cat_info = CATEGORIES.get(cat_key, {"label": cat_key, "color": "#2563EB"})

        # ── Top Row: Icon badge + Name/Category + Checkbox ────────────────
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(
            row=0, column=0, sticky="ew",
            padx=PADDING["md"], pady=(PADDING["md"], PADDING["xs"]),
        )
        header.grid_columnconfigure(1, weight=1)

        icon_box = ctk.CTkFrame(
            header,
            width=40,
            height=40,
            corner_radius=10,
            fg_color=BG_INPUT,
            border_width=1,
            border_color=BORDER,
        )
        icon_box.grid(row=0, column=0, sticky="w", padx=(0, 10))
        icon_box.grid_propagate(False)

        icon_lbl = ctk.CTkLabel(
            icon_box,
            text=app["icon_char"],
            font=FONTS["icon"],
            text_color=TEXT_PRIMARY,
        )
        icon_lbl.place(relx=0.5, rely=0.5, anchor="center")

        title_col = ctk.CTkFrame(header, fg_color="transparent")
        title_col.grid(row=0, column=1, sticky="ew")

        self._name_lbl = ctk.CTkLabel(
            title_col,
            text=app["name"],
            font=FONTS["subheading"],
            text_color=TEXT_PRIMARY,
            anchor="w",
        )
        self._name_lbl.pack(anchor="w")

        cat_pill = ctk.CTkLabel(
            title_col,
            text=cat_info["label"],
            font=FONTS["badge"],
            text_color="#FFFFFF",
            fg_color=cat_info["color"],
            corner_radius=6,
            height=18,
            padx=7,
            pady=1,
        )
        cat_pill.pack(anchor="w", pady=(2, 0))

        self.checkbox = ctk.CTkCheckBox(
            header,
            text="",
            variable=self._selected,
            width=22,
            height=22,
            checkbox_width=20,
            checkbox_height=20,
            corner_radius=6,
            fg_color=ACCENT,
            hover_color=ACCENT_HOVER,
            border_color=BORDER,
            command=self._on_check,
        )
        self.checkbox.grid(row=0, column=2, sticky="ne", padx=(6, 0))

        # ── Middle Row: Description ───────────────────────────────────────
        self._desc_lbl = ctk.CTkLabel(
            self,
            text=app["description"],
            font=FONTS["small"],
            text_color=TEXT_SECONDARY,
            anchor="nw",
            justify="left",
            wraplength=275,
        )
        self._desc_lbl.grid(
            row=1, column=0, sticky="nsew",
            padx=PADDING["md"], pady=(2, PADDING["xs"]),
        )

        # ── Bottom Row: File size + optional Version dropdown ─────────────
        footer = ctk.CTkFrame(self, fg_color="transparent")
        footer.grid(
            row=2, column=0, sticky="ew",
            padx=PADDING["md"], pady=(0, PADDING["md"]),
        )
        footer.grid_columnconfigure(0, weight=1)

        size_lbl = ctk.CTkLabel(
            footer,
            text=f"💾 {app['size']}",
            font=FONTS["small"],
            text_color=TEXT_MUTED,
            anchor="w",
        )
        size_lbl.grid(row=0, column=0, sticky="w")

        if app.get("has_version_select"):
            self.version_dropdown = ctk.CTkOptionMenu(
                footer,
                values=app.get("versions", []),
                variable=self._version_var,
                width=132,
                height=26,
                corner_radius=7,
                fg_color=BTN_SECONDARY,
                button_color=ACCENT,
                button_hover_color=ACCENT_HOVER,
                text_color=TEXT_PRIMARY,
                dropdown_fg_color=BG_CARD,
                dropdown_hover_color=BG_CARD_HOVER,
                dropdown_text_color=TEXT_PRIMARY,
                font=FONTS["small"],
            )
            self.version_dropdown.grid(row=0, column=1, sticky="e")

        self._clickable_widgets = [
            self, header, icon_box, icon_lbl, title_col,
            self._name_lbl, cat_pill, self._desc_lbl, footer, size_lbl,
        ]

    def _bind_click(self):
        for w in self._clickable_widgets:
            w.bind("<Button-1>", self._toggle)
            w.bind("<Enter>", self._hover_enter)
            w.bind("<Leave>", self._hover_leave)

    def _toggle(self, _=None):
        self._selected.set(not self._selected.get())
        self._on_check()

    def _on_check(self):
        sel = self._selected.get()
        self.configure(
            fg_color=BG_CARD_SELECTED if sel else BG_CARD,
            border_width=2 if sel else 1,
            border_color=BORDER_SELECTED if sel else BORDER,
        )
        if self.on_toggle:
            self.on_toggle(self.app_data["id"], sel)

    def _hover_enter(self, _=None):
        if not self._selected.get():
            self.configure(fg_color=BG_CARD_HOVER)

    def _hover_leave(self, _=None):
        if not self._selected.get():
            self.configure(fg_color=BG_CARD)

    # ── Public API ────────────────────────────────────────────────────────
    def is_selected(self) -> bool:
        return self._selected.get()

    def set_selected(self, value: bool):
        self._selected.set(value)
        self._on_check()

    def get_version(self) -> str:
        return self._version_var.get()

    def get_app_id(self) -> str:
        return self.app_data["id"]


# ─────────────────────────────────────────────────────────────────────────────

class ProgressRow(ctk.CTkFrame):
    """Hàng tiến trình tải & cài đặt dạng card gọn gàng"""

    def __init__(self, parent, app_data: Dict[str, Any], **kwargs):
        self.app_data = app_data
        super().__init__(
            parent,
            fg_color=BG_CARD,
            border_width=1,
            border_color=BORDER,
            corner_radius=10,
            **kwargs,
        )
        self._build_ui()

    def _build_ui(self):
        self.grid_columnconfigure(1, weight=1)
        app = self.app_data

        # Icon + App name
        nf = ctk.CTkFrame(self, fg_color="transparent", width=185)
        nf.grid(
            row=0, column=0, sticky="w",
            padx=(PADDING["md"], PADDING["sm"]), pady=PADDING["md"],
        )
        nf.grid_propagate(False)

        ctk.CTkLabel(
            nf, text=app["icon_char"],
            font=FONTS["icon_small"], text_color=TEXT_PRIMARY, width=28,
        ).pack(side="left")
        ctk.CTkLabel(
            nf, text=app["name"],
            font=FONTS["body_bold"], text_color=TEXT_PRIMARY, anchor="w",
        ).pack(side="left", fill="x", expand=True)

        # Progress bar + status detail
        pf = ctk.CTkFrame(self, fg_color="transparent")
        pf.grid(
            row=0, column=1, sticky="ew",
            padx=PADDING["sm"], pady=PADDING["md"],
        )
        pf.grid_columnconfigure(0, weight=1)

        self.progress_bar = ctk.CTkProgressBar(
            pf,
            height=SIZES["progress_height"],
            corner_radius=4,
            fg_color=PROGRESS_BG,
            progress_color=PROGRESS_FILL,
        )
        self.progress_bar.set(0)
        self.progress_bar.grid(row=0, column=0, sticky="ew", pady=(0, 5))

        self.status_label = ctk.CTkLabel(
            pf, text="Đang chờ trong hàng đợi...",
            font=FONTS["small"], text_color=TEXT_MUTED, anchor="w",
        )
        self.status_label.grid(row=1, column=0, sticky="w")

        # Right status pill
        self.result_label = ctk.CTkLabel(
            self,
            text="⏳ Chờ",
            font=FONTS["badge"],
            text_color=TEXT_MUTED,
            fg_color=BG_INPUT,
            corner_radius=6,
            width=86,
            height=26,
        )
        self.result_label.grid(
            row=0, column=2,
            padx=(PADDING["sm"], PADDING["md"]), pady=PADDING["md"],
        )

    def update_progress(self, progress: float, downloaded: int,
                        total: int, speed: float):
        from ..core.downloader import format_bytes, format_speed
        clamped = max(0.0, min(progress, 1.0))
        self.progress_bar.set(clamped)
        pct = f"{clamped * 100:.0f}%"
        if total > 0:
            txt = (
                f"Đang tải  •  {format_bytes(downloaded)} / {format_bytes(total)}"
                f"  •  {format_speed(speed)}"
            )
        elif downloaded > 0:
            txt = f"Đang tải  •  {format_bytes(downloaded)}  •  {format_speed(speed)}"
        else:
            txt = "Đã tải xong, chuẩn bị cài đặt..."
        self.status_label.configure(text=txt, text_color=TEXT_SECONDARY)
        self.result_label.configure(text=pct, text_color=ACCENT)

    def set_status_downloading(self):
        self.progress_bar.configure(progress_color=PROGRESS_FILL)

    def set_status_wsl(self):
        self.progress_bar.configure(progress_color=WARNING)
        self.progress_bar.set(0.25)
        self.status_label.configure(
            text="Đang thiết lập WSL (yêu cầu bởi Docker Desktop)...",
            text_color=WARNING,
        )
        self.result_label.configure(text="⚙️ WSL", text_color=WARNING)

    def set_status_installing(self):
        self.progress_bar.configure(progress_color=WARNING)
        self.progress_bar.set(1.0)
        self.status_label.configure(
            text="Đang cài đặt im lặng trong nền...", text_color=WARNING,
        )
        self.result_label.configure(text="⚙️ Cài đặt", text_color=WARNING)

    def set_status_complete(self, needs_reboot: bool = False):
        self.progress_bar.configure(progress_color=SUCCESS)
        self.progress_bar.set(1.0)
        msg = "Hoàn thành (cần khởi động lại máy)" if needs_reboot else "Cài đặt hoàn tất!"
        self.status_label.configure(text=msg, text_color=SUCCESS)
        self.result_label.configure(text="✅ Xong", text_color=SUCCESS)

    def set_status_error(self, message: str):
        self.progress_bar.configure(progress_color=ERROR)
        self.status_label.configure(text=message, text_color=ERROR)
        self.result_label.configure(text="❌ Lỗi", text_color=ERROR)

    def set_status_cancelled(self):
        self.status_label.configure(text="Đã hủy theo yêu cầu", text_color=TEXT_MUTED)
        self.result_label.configure(text="⛔ Đã hủy", text_color=TEXT_MUTED)
