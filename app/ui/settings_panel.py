"""
Settings Panel - Box gọn gàng chỉnh định dạng ngày tháng Windows
"""

import re
from datetime import date
import tkinter as tk
import customtkinter as ctk

from .styles import (
    BG_CARD, BG_INPUT,
    ACCENT, ACCENT_HOVER,
    TEXT_PRIMARY, TEXT_SECONDARY, TEXT_MUTED,
    BORDER, SUCCESS, ERROR, WARNING,
    BTN_SECONDARY, BTN_SECONDARY_HOVER,
    FONTS, PADDING,
)

DATE_FORMAT_PRESETS = [
    ("dd/MM/yyyy (VN)",   "dd/MM/yyyy",  "dddd, dd MMMM yyyy"),
    ("MM/dd/yyyy (US)",   "MM/dd/yyyy",  "dddd, MMMM dd, yyyy"),
    ("yyyy-MM-dd (ISO)",  "yyyy-MM-dd",  "yyyy MMMM dd, dddd"),
    ("dd-MM-yyyy",        "dd-MM-yyyy",  "dddd dd-MM-yyyy"),
    ("dd.MM.yyyy (EU)",   "dd.MM.yyyy",  "dddd, dd. MMMM yyyy"),
    ("d/M/yyyy (Ngắn)",   "d/M/yyyy",    "dddd, d MMMM yyyy"),
]


class SettingsPanel(ctk.CTkFrame):
    """Một box nhỏ gọn duy nhất để đổi định dạng ngày tháng Windows"""

    def __init__(self, parent, **kwargs):
        super().__init__(
            parent,
            fg_color="transparent",
            **kwargs,
        )
        self.grid_columnconfigure(0, weight=1)
        self._selected_preset = tk.StringVar(value=DATE_FORMAT_PRESETS[0][1])
        self._build_ui()
        self._load_current_format()

    def _build_ui(self):
        # Một box nhỏ gọn căn giữa (tối đa 580px)
        card = ctk.CTkFrame(
            self,
            width=580,
            fg_color=BG_CARD,
            border_width=1,
            border_color=BORDER,
            corner_radius=12,
        )
        card.grid(row=0, column=0, pady=PADDING["sm"])
        card.grid_columnconfigure(0, weight=1)

        # ── Header gọn ────────────────────────────────────────────────────
        header = ctk.CTkFrame(card, fg_color="transparent")
        header.grid(
            row=0, column=0, sticky="ew",
            padx=PADDING["lg"], pady=(PADDING["md"], PADDING["sm"]),
        )
        header.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            header, text="🗓️", font=FONTS["icon"], text_color=TEXT_PRIMARY,
        ).grid(row=0, column=0, padx=(0, 8))

        title_wrap = ctk.CTkFrame(header, fg_color="transparent")
        title_wrap.grid(row=0, column=1, sticky="w")
        ctk.CTkLabel(
            title_wrap,
            text="Định dạng Ngày tháng Windows",
            font=FONTS["subheading"], text_color=TEXT_PRIMARY, anchor="w",
        ).pack(anchor="w")

        cur_row = ctk.CTkFrame(title_wrap, fg_color="transparent")
        cur_row.pack(anchor="w")
        ctk.CTkLabel(
            cur_row, text="Hiện tại:",
            font=FONTS["small"], text_color=TEXT_MUTED,
        ).pack(side="left", padx=(0, 4))
        self.current_label = ctk.CTkLabel(
            cur_row, text="...",
            font=FONTS["mono_bold"], text_color=ACCENT,
        )
        self.current_label.pack(side="left")

        ctk.CTkButton(
            header,
            text="⚙️ Region",
            font=FONTS["small"],
            height=26, width=82,
            fg_color=BTN_SECONDARY,
            hover_color=BTN_SECONDARY_HOVER,
            text_color=TEXT_PRIMARY,
            corner_radius=7,
            command=self._open_region_settings,
        ).grid(row=0, column=2, sticky="e")

        # ── 6 Preset gọn trong lưới 3x2 ───────────────────────────────────
        pf = ctk.CTkFrame(card, fg_color=BG_INPUT, corner_radius=9)
        pf.grid(
            row=1, column=0, sticky="ew",
            padx=PADDING["lg"], pady=(0, PADDING["sm"]),
        )
        for c in range(3):
            pf.grid_columnconfigure(c, weight=1)

        for i, (label, short, _) in enumerate(DATE_FORMAT_PRESETS):
            r, c = i // 3, i % 3
            ctk.CTkRadioButton(
                pf,
                text=label,
                font=FONTS["small"],
                text_color=TEXT_PRIMARY,
                variable=self._selected_preset,
                value=short,
                radiobutton_width=16,
                radiobutton_height=16,
                fg_color=ACCENT,
                hover_color=ACCENT_HOVER,
                border_color=BORDER,
                command=self._on_preset,
            ).grid(row=r, column=c, sticky="w", padx=12, pady=7)

        # ── Tự nhập + Xem trước trên cùng 1 hàng ──────────────────────────
        row_mid = ctk.CTkFrame(card, fg_color="transparent")
        row_mid.grid(
            row=2, column=0, sticky="ew",
            padx=PADDING["lg"], pady=(0, PADDING["sm"]),
        )
        row_mid.grid_columnconfigure(0, weight=1)

        self.custom_entry = ctk.CTkEntry(
            row_mid,
            placeholder_text="Tự nhập (vd: dd/MM/yyyy)",
            font=FONTS["monospace"],
            height=32,
            fg_color=BG_INPUT,
            border_color=BORDER,
            text_color=TEXT_PRIMARY,
            corner_radius=7,
        )
        self.custom_entry.grid(row=0, column=0, sticky="ew", padx=(0, PADDING["sm"]))
        self.custom_entry.bind("<KeyRelease>", self._on_custom)

        preview_pill = ctk.CTkFrame(row_mid, fg_color=BG_INPUT, corner_radius=7, height=32)
        preview_pill.grid(row=0, column=1, sticky="e")
        self.preview_label = ctk.CTkLabel(
            preview_pill, text="",
            font=FONTS["mono_bold"], text_color=SUCCESS,
        )
        self.preview_label.pack(padx=12, pady=5)

        # ── Nút Áp dụng + trạng thái ──────────────────────────────────────
        bf = ctk.CTkFrame(card, fg_color="transparent")
        bf.grid(
            row=3, column=0, sticky="ew",
            padx=PADDING["lg"], pady=(0, PADDING["md"]),
        )
        bf.grid_columnconfigure(1, weight=1)

        self.apply_btn = ctk.CTkButton(
            bf,
            text="✅ Áp dụng ngay",
            font=FONTS["button_small"],
            height=32, width=136,
            fg_color=ACCENT,
            hover_color=ACCENT_HOVER,
            text_color="#FFFFFF",
            corner_radius=7,
            command=self._apply,
        )
        self.apply_btn.grid(row=0, column=0, sticky="w")

        self.status_label = ctk.CTkLabel(
            bf, text="Thay đổi ngay, không cần khởi động lại",
            font=FONTS["small"], text_color=TEXT_MUTED, anchor="w",
        )
        self.status_label.grid(row=0, column=1, padx=(10, 0), sticky="w")

        self._update_preview(DATE_FORMAT_PRESETS[0][1])

    # ─── Logic ────────────────────────────────────────────────────────────

    def _load_current_format(self):
        try:
            from ..core.system_settings import get_current_date_formats
            info = get_current_date_formats()
            self.current_label.configure(
                text=info.get("sShortDate") or "Chưa đặt"
            )
        except Exception:
            self.current_label.configure(text="Không đọc được")

    def _on_preset(self):
        self.custom_entry.delete(0, "end")
        self._update_preview(self._selected_preset.get())

    def _on_custom(self, _=None):
        val = self.custom_entry.get().strip()
        if val:
            self._selected_preset.set("")
            self._update_preview(val)

    def _update_preview(self, fmt: str):
        today = date.today()
        try:
            replacements = {
                "dddd": today.strftime("%A"),
                "ddd":  today.strftime("%a"),
                "dd":   f"{today.day:02d}",
                "d":    str(today.day),
                "MMMM": today.strftime("%B"),
                "MMM":  today.strftime("%b"),
                "MM":   f"{today.month:02d}",
                "M":    str(today.month),
                "yyyy": f"{today.year:04d}",
                "yy":   f"{today.year % 100:02d}",
            }
            pattern = re.compile(r"dddd|ddd|dd|d|MMMM|MMM|MM|M|yyyy|yy")
            preview = pattern.sub(lambda m: replacements[m.group(0)], fmt)
            self.preview_label.configure(text=preview, text_color=SUCCESS)
        except Exception:
            self.preview_label.configure(text=fmt, text_color=TEXT_MUTED)

    def _apply(self):
        custom = self.custom_entry.get().strip()
        short_fmt = custom if custom else self._selected_preset.get()
        if not short_fmt:
            self._set_status("⚠️ Chưa chọn format!", WARNING)
            return

        long_fmt = "dddd, dd MMMM yyyy"
        for _, s, l in DATE_FORMAT_PRESETS:
            if s == short_fmt:
                long_fmt = l
                break

        self.apply_btn.configure(state="disabled", text="⏳ Đang áp dụng...")
        self.after(50, lambda: self._do_apply(short_fmt, long_fmt))

    def _do_apply(self, short_fmt: str, long_fmt: str):
        from ..core.system_settings import set_date_format
        ok, msg = set_date_format(short_fmt, long_fmt)
        if ok:
            self._set_status(f"✅ {msg} ({short_fmt})", SUCCESS)
            self.current_label.configure(text=short_fmt)
        else:
            self._set_status(f"❌ {msg}", ERROR)
        self.apply_btn.configure(state="normal", text="✅ Áp dụng ngay")

    def _set_status(self, text: str, color):
        self.status_label.configure(text=text, text_color=color)

    def _open_region_settings(self):
        from ..core.system_settings import open_region_settings
        open_region_settings()
