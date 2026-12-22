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

# ─── Fonts (Apple San Francisco family + fallback an toàn cho Windows) ──────
UI_FONT_DISPLAY = "SF Pro Display"
UI_FONT_TEXT    = "SF Pro Text"
UI_FONT_MONO    = "SF Mono"
UI_FONT_EMOJI   = "Segoe UI Emoji"

FONTS = {
    "title":        (UI_FONT_DISPLAY, 20, "bold"),
    "subtitle":     (UI_FONT_TEXT, 12),
    "heading":      (UI_FONT_DISPLAY, 15, "bold"),
    "subheading":   (UI_FONT_DISPLAY, 13, "bold"),
    "body":         (UI_FONT_TEXT, 12),
    "body_bold":    (UI_FONT_TEXT, 12, "bold"),
    "small":        (UI_FONT_TEXT, 11),
    "badge":        (UI_FONT_TEXT, 10, "bold"),
    "icon":         (UI_FONT_EMOJI, 20),
    "icon_small":   (UI_FONT_EMOJI, 15),
    "monospace":    (UI_FONT_MONO, 12),
    "mono_bold":    (UI_FONT_MONO, 13, "bold"),
    "button":       (UI_FONT_TEXT, 12, "bold"),
    "button_small": (UI_FONT_TEXT, 11, "bold"),
}


def resolve_fonts():
    """
    Kiểm tra font San Francisco đã cài trên máy chưa (sau khi Tk root khởi tạo).
    Nếu chưa cài, tự động fallback về Segoe UI / Consolas để không bị vỡ chữ trên Windows.
    """
    try:
        import tkinter.font as tkfont
        installed = set(tkfont.families())
    except Exception:
        return

    def pick(candidates, default):
        for name in candidates:
            if name in installed:
                return name
        return default

    display = pick(["SF Pro Display", "SF Pro", "Segoe UI Variable Display", "Segoe UI"], "Segoe UI")
    text    = pick(["SF Pro Text", "SF Pro", "Segoe UI Variable Text", "Segoe UI"], "Segoe UI")
    mono    = pick(["SF Mono", "Cascadia Mono", "Consolas"], "Consolas")
    emoji   = pick(["Apple Color Emoji", "Segoe UI Emoji", "Noto Color Emoji"], "Segoe UI Emoji")

    FONTS["title"]        = (display, 20, "bold")
    FONTS["subtitle"]     = (text, 12)
    FONTS["heading"]      = (display, 15, "bold")
    FONTS["subheading"]   = (display, 13, "bold")
    FONTS["body"]         = (text, 12)
    FONTS["body_bold"]    = (text, 12, "bold")
    FONTS["small"]        = (text, 11)
    FONTS["badge"]        = (text, 10, "bold")
    FONTS["icon"]         = (emoji, 20)
    FONTS["icon_small"]   = (emoji, 15)
    FONTS["monospace"]    = (mono, 12)
    FONTS["mono_bold"]    = (mono, 13, "bold")
    FONTS["button"]       = (text, 12, "bold")
    FONTS["button_small"] = (text, 11, "bold")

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
