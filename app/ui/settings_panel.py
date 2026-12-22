"""
Settings Panel - Chỉnh định dạng ngày tháng Windows với giao diện gọn gàng
"""

import tkinter as tk
import customtkinter as ctk

from .styles import (
    BG_SECONDARY, BG_CARD, BG_INPUT,
    ACCENT, ACCENT_HOVER,
    TEXT_PRIMARY, TEXT_SECONDARY, TEXT_MUTED,
    BORDER, SUCCESS, ERROR, WARNING,
    BTN_SECONDARY, BTN_SECONDARY_HOVER,
    FONTS, PADDING,
)

DATE_FORMAT_PRESETS = [
    ("dd/MM/yyyy  (Việt Nam)",  "dd/MM/yyyy",  "dddd, dd MMMM yyyy"),
    ("MM/dd/yyyy  (Mỹ)",        "MM/dd/yyyy",  "dddd, MMMM dd, yyyy"),
    ("yyyy-MM-dd  (ISO 8601)",  "yyyy-MM-dd",  "yyyy MMMM dd, dddd"),
    ("dd-MM-yyyy  (Dấu gạch)",  "dd-MM-yyyy",  "dddd dd-MM-yyyy"),
    ("dd.MM.yyyy  (Châu Âu)",   "dd.MM.yyyy",  "dddd, dd. MMMM yyyy"),
    ("d/M/yyyy    (Ngắn gọn)",  "d/M/yyyy",    "dddd, d MMMM yyyy"),
]


class SettingsPanel(ctk.CTkFrame):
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

    # ─── Build ────────────────────────────────────────────────────────────

    def _build_ui(self):
        # ── Card 1: Header & Current Format ───────────────────────────────
        top_card = ctk.CTkFrame(
            self,
            fg_color=BG_CARD,
            border_width=1,
            border_color=BORDER,
            corner_radius=12,
        )
        top_card.grid(row=0, column=0, sticky="ew", pady=(0, PADDING["md"]))
        top_card.grid_columnconfigure(1, weight=1)

        icon_box = ctk.CTkFrame(
            top_card, width=44, height=44, corner_radius=10,
            fg_color=BG_INPUT, border_width=1, border_color=BORDER,
        )
        icon_box.grid(row=0, column=0, padx=(PADDING["lg"], PADDING["md"]), pady=PADDING["lg"])
        icon_box.grid_propagate(False)
        ctk.CTkLabel(
            icon_box, text="🗓️", font=FONTS["icon"], text_color=TEXT_PRIMARY,
        ).place(relx=0.5, rely=0.5, anchor="center")

        title_col = ctk.CTkFrame(top_card, fg_color="transparent")
        title_col.grid(row=0, column=1, sticky="w", pady=PADDING["lg"])

        ctk.CTkLabel(
            title_col,
            text="Định dạng Ngày tháng Windows",
            font=FONTS["heading"], text_color=TEXT_PRIMARY, anchor="w",
        ).pack(anchor="w")
        ctk.CTkLabel(
            title_col,
            text="Áp dụng trực tiếp vào Registry và cập nhật ngay không cần khởi động lại máy",
            font=FONTS["small"], text_color=TEXT_SECONDARY, anchor="w",
        ).pack(anchor="w", pady=(2, 0))

        right_col = ctk.CTkFrame(top_card, fg_color="transparent")
        right_col.grid(row=0, column=2, padx=PADDING["lg"], pady=PADDING["lg"], sticky="e")

        cur_pill = ctk.CTkFrame(right_col, fg_color=BG_INPUT, corner_radius=8)
        cur_pill.pack(side="left", padx=(0, PADDING["sm"]))
        ctk.CTkLabel(
            cur_pill, text="Hiện tại:",
            font=FONTS["small"], text_color=TEXT_MUTED,
        ).pack(side="left", padx=(10, 4), pady=6)
        self.current_label = ctk.CTkLabel(
            cur_pill, text="...",
            font=FONTS["mono_bold"], text_color=ACCENT,
        )
        self.current_label.pack(side="left", padx=(0, 10), pady=6)

        ctk.CTkButton(
            right_col,
            text="⚙️ Region Settings",
            font=FONTS["button_small"],
            height=32, width=136,
            fg_color=BTN_SECONDARY,
            hover_color=BTN_SECONDARY_HOVER,
            text_color=TEXT_PRIMARY,
            corner_radius=8,
            command=self._open_region_settings,
        ).pack(side="left")

        # ── Card 2: Presets + Custom + Preview ────────────────────────────
        body_card = ctk.CTkFrame(
            self,
            fg_color=BG_CARD,
            border_width=1,
            border_color=BORDER,
            corner_radius=12,
        )
        body_card.grid(row=1, column=0, sticky="ew")
        body_card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            body_card, text="Chọn định dạng có sẵn",
            font=FONTS["subheading"], text_color=TEXT_PRIMARY, anchor="w",
        ).grid(
            row=0, column=0, sticky="w",
            padx=PADDING["lg"], pady=(PADDING["lg"], PADDING["sm"]),
        )

        # Preset radio grid (3 columns x 2 rows)
        pf = ctk.CTkFrame(body_card, fg_color="transparent")
        pf.grid(row=1, column=0, sticky="ew", padx=PADDING["lg"], pady=(0, PADDING["md"]))
        for c in range(3):
            pf.grid_columnconfigure(c, weight=1)

        for i, (label, short, _) in enumerate(DATE_FORMAT_PRESETS):
            r, c = i // 3, i % 3
            cell = ctk.CTkFrame(
                pf, fg_color=BG_INPUT, corner_radius=8,
                border_width=1, border_color=BORDER,
            )
            cell.grid(row=r, column=c, sticky="ew", padx=4, pady=4)
            ctk.CTkRadioButton(
                cell,
                text=label,
                font=FONTS["body"],
                text_color=TEXT_PRIMARY,
                variable=self._selected_preset,
                value=short,
                fg_color=ACCENT,
                hover_color=ACCENT_HOVER,
                border_color=BORDER,
                command=self._on_preset,
            ).pack(anchor="w", padx=12, pady=10)

        # Custom input + Live Preview side-by-side
        bottom_grid = ctk.CTkFrame(body_card, fg_color="transparent")
        bottom_grid.grid(
            row=2, column=0, sticky="ew",
            padx=PADDING["lg"], pady=(0, PADDING["md"]),
        )
        bottom_grid.grid_columnconfigure(0, weight=1)
        bottom_grid.grid_columnconfigure(1, weight=1)

        # Left: custom input
        cf = ctk.CTkFrame(bottom_grid, fg_color=BG_INPUT, corner_radius=10)
        cf.grid(row=0, column=0, sticky="nsew", padx=(0, PADDING["sm"]))
        cf.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            cf, text="Hoặc nhập định dạng tùy chỉnh",
            font=FONTS["small"], text_color=TEXT_SECONDARY, anchor="w",
        ).grid(row=0, column=0, sticky="w", padx=PADDING["md"], pady=(PADDING["md"], 4))

        self.custom_entry = ctk.CTkEntry(
            cf,
            placeholder_text="vd: dd/MM/yyyy",
            font=FONTS["monospace"],
            height=34,
            fg_color=BG_CARD,
            border_color=BORDER,
            text_color=TEXT_PRIMARY,
            corner_radius=8,
        )
        self.custom_entry.grid(row=1, column=0, sticky="ew", padx=PADDING["md"])
        self.custom_entry.bind("<KeyRelease>", self._on_custom)

        ctk.CTkLabel(
            cf, text="d = ngày   •   M = tháng   •   y = năm",
            font=FONTS["small"], text_color=TEXT_MUTED, anchor="w",
        ).grid(row=2, column=0, sticky="w", padx=PADDING["md"], pady=(4, PADDING["md"]))

        # Right: live preview
        pvf = ctk.CTkFrame(bottom_grid, fg_color=BG_INPUT, corner_radius=10)
        pvf.grid(row=0, column=1, sticky="nsew", padx=(PADDING["sm"], 0))
        pvf.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            pvf, text="Xem trước (ngày hôm nay)",
            font=FONTS["small"], text_color=TEXT_SECONDARY, anchor="w",
        ).grid(row=0, column=0, sticky="w", padx=PADDING["md"], pady=(PADDING["md"], 4))

        self.preview_label = ctk.CTkLabel(
            pvf, text="",
            font=("Consolas", 16, "bold"),
            text_color=SUCCESS, anchor="w",
        )
        self.preview_label.grid(
            row=1, column=0, sticky="w",
            padx=PADDING["md"], pady=(4, PADDING["md"]),
        )

        # Apply button + status feedback
        bf = ctk.CTkFrame(body_card, fg_color="transparent")
        bf.grid(
            row=3, column=0, sticky="ew",
            padx=PADDING["lg"], pady=(0, PADDING["lg"]),
        )
        bf.grid_columnconfigure(1, weight=1)

        self.apply_btn = ctk.CTkButton(
            bf,
            text="✅  Áp dụng ngay",
            font=FONTS["button"],
            height=38, width=170,
            fg_color=ACCENT,
            hover_color=ACCENT_HOVER,
            text_color="#FFFFFF",
            corner_radius=8,
            command=self._apply,
        )
        self.apply_btn.grid(row=0, column=0)

        self.status_label = ctk.CTkLabel(
            bf, text="",
            font=FONTS["body"], text_color=TEXT_MUTED, anchor="w",
        )
        self.status_label.grid(row=0, column=1, padx=(PADDING["md"], 0), sticky="w")

        # Init preview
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
        import re
        from datetime import date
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
            self.preview_label.configure(
                text=f"{preview}   ({fmt})",
                text_color=SUCCESS,
            )
        except Exception:
            self.preview_label.configure(
                text=f"{fmt}", text_color=TEXT_MUTED,
            )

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
            self._set_status(f"✅ {msg}  →  {short_fmt}", SUCCESS)
            self.current_label.configure(text=short_fmt)
        else:
            self._set_status(f"❌ {msg}", ERROR)
        self.apply_btn.configure(state="normal", text="✅  Áp dụng ngay")

    def _set_status(self, text: str, color):
        self.status_label.configure(text=text, text_color=color)

    def _open_region_settings(self):
        from ..core.system_settings import open_region_settings
        open_region_settings()
