"""
Styles - Bảng màu chuẩn Windows 11 Fluent / Modern Slate dạng (light, dark) tuple.
CustomTkinter tự động chọn màu phù hợp theo appearance mode.
"""

# ─── Backgrounds ───────────────────────────────────────────────────────────
BG_PRIMARY       = ("#F3F5F9", "#0F172A")   # Nền chính (canvas)
BG_SECONDARY     = ("#FFFFFF", "#1E293B")   # Header, footer, panels
BG_CARD          = ("#FFFFFF", "#1E293B")   # Card mặc định
BG_CARD_HOVER    = ("#F8FAFC", "#273449")   # Card khi hover
BG_CARD_SELECTED = ("#EFF6FF", "#172554")   # Card khi được chọn
BG_INPUT         = ("#F1F5F9", "#0F172A")   # Input, badge nền nhẹ
BG_PILL          = ("#E2E8F0", "#334155")   # Filter pill chưa chọn
BG_PILL_HOVER    = ("#CBD5E1", "#475569")   # Filter pill hover

# ─── Accent (Fluent Blue) ──────────────────────────────────────────────────
ACCENT           = ("#2563EB", "#3B82F6")
ACCENT_HOVER     = ("#1D4ED8", "#2563EB")
ACCENT_SOFT      = ("#DBEAFE", "#1E3A8A")

# ─── Text ──────────────────────────────────────────────────────────────────
TEXT_PRIMARY     = ("#0F172A", "#F8FAFC")
TEXT_SECONDARY   = ("#475569", "#94A3B8")
TEXT_MUTED       = ("#64748B", "#64748B")

# ─── Borders ───────────────────────────────────────────────────────────────
BORDER           = ("#E2E8F0", "#334155")
BORDER_SELECTED  = ("#2563EB", "#3B82F6")
DIVIDER          = ("#E2E8F0", "#334155")

# ─── Status ────────────────────────────────────────────────────────────────
SUCCESS          = ("#16A34A", "#22C55E")
ERROR            = ("#DC2626", "#EF4444")
WARNING          = ("#D97706", "#F59E0B")

# ─── Buttons ───────────────────────────────────────────────────────────────
BTN_PRIMARY         = ACCENT
BTN_PRIMARY_HOVER   = ACCENT_HOVER
BTN_SECONDARY       = ("#F1F5F9", "#334155")
BTN_SECONDARY_HOVER = ("#E2E8F0", "#475569")

# ─── Misc ──────────────────────────────────────────────────────────────────
PROGRESS_BG      = ("#E2E8F0", "#0F172A")
PROGRESS_FILL    = ACCENT
SCROLLBAR        = ("#CBD5E1", "#334155")

# ─── Fonts ─────────────────────────────────────────────────────────────────
FONTS = {
    "title":        ("Segoe UI", 20, "bold"),
    "subtitle":     ("Segoe UI", 12),
    "heading":      ("Segoe UI", 15, "bold"),
    "subheading":   ("Segoe UI", 13, "bold"),
    "body":         ("Segoe UI", 12),
    "body_bold":    ("Segoe UI", 12, "bold"),
    "small":        ("Segoe UI", 11),
    "badge":        ("Segoe UI", 10, "bold"),
    "icon":         ("Segoe UI Emoji", 20),
    "icon_small":   ("Segoe UI Emoji", 15),
    "monospace":    ("Consolas", 12),
    "mono_bold":    ("Consolas", 13, "bold"),
    "button":       ("Segoe UI", 12, "bold"),
    "button_small": ("Segoe UI", 11, "bold"),
}

# ─── Sizes ─────────────────────────────────────────────────────────────────
SIZES = {
    "window_width":        1080,
    "window_height":        740,
    "card_height":          168,
    "border_radius":         12,
    "button_height":         38,
    "button_height_small":   30,
    "progress_height":        8,
    "header_height":         68,
    "footer_height":         64,
}

# ─── Padding ───────────────────────────────────────────────────────────────
PADDING = {
    "xs":  4,
    "sm":  8,
    "md": 14,
    "lg": 20,
    "xl": 28,
}
