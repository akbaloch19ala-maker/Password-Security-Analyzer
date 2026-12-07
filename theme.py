"""Centralized design tokens for Password Security Analyzer (Teal & White SaaS).

Preserves the teal-and-white surface palette while enforcing pure black/near-black
typography and readable font sizes across all pages.
"""

LIGHT_TOKENS = {
    "mode": "light",
    "bg": "#F4F8F6",
    "surface": "#FFFFFF",
    "surface_hover": "#ECF5F3",
    "surface_subtle": "#F8FBFA",
    "border": "#D9E5E1",
    "border_strong": "#B7C9C3",
    "shadow_rgb": (24, 51, 47),
    "primary": "#087F73",
    "primary_grad_top": "#087F73",
    "primary_hover": "#065F56",
    "primary_pressed": "#054E47",
    "primary_tint": "#ECF5F3",
    "primary_focus": "#087F73",
    # Pure black / near-black typography for maximum legibility
    "text_heading": "#000000",
    "text_label": "#000000",
    "text_table": "#111111",
    "text_body": "#222222",
    "text_muted": "#222222",
    "text_on_primary": "#FFFFFF",
    # Semantic status colors only
    "success": "#16A34A",
    "success_bg": "#F0FDF4",
    "warning": "#D97706",
    "warning_bg": "#FFFBEB",
    "danger": "#DC2626",
    "danger_bg": "#FEF2F2",
    "neutral_badge_bg": "#ECF5F3",
    "neutral_badge_fg": "#000000",
    # Chart bucket colors
    "chart_very_weak": "#EF4444",
    "chart_weak": "#F97316",
    "chart_fair": "#F59E0B",
    "chart_strong": "#0D9488",
    "chart_very_strong": "#16A34A",
    "chart_track": "#E6EEEA",
}

DARK_TOKENS = {
    "mode": "dark",
    "bg": "#0B1120",
    "surface": "#111827",
    "surface_hover": "#1E293B",
    "surface_subtle": "#0F172A",
    "border": "#1F2937",
    "border_strong": "#334155",
    "shadow_rgb": (0, 0, 0),
    "primary": "#14B8A6",
    "primary_grad_top": "#14B8A6",
    "primary_hover": "#0D9488",
    "primary_pressed": "#0F766E",
    "primary_tint": "#042F2E",
    "primary_focus": "#2DD4BF",
    "text_heading": "#FFFFFF",
    "text_label": "#FFFFFF",
    "text_table": "#F3F4F6",
    "text_body": "#E5E7EB",
    "text_muted": "#D1D5DB",
    "text_on_primary": "#FFFFFF",
    "success": "#22C55E",
    "success_bg": "#052E16",
    "warning": "#F59E0B",
    "warning_bg": "#451A03",
    "danger": "#EF4444",
    "danger_bg": "#450A0A",
    "neutral_badge_bg": "#1F2937",
    "neutral_badge_fg": "#E5E7EB",
    "chart_very_weak": "#EF4444",
    "chart_weak": "#F97316",
    "chart_fair": "#F59E0B",
    "chart_strong": "#14B8A6",
    "chart_very_strong": "#22C55E",
    "chart_track": "#1F2937",
}

FONT_FAMILY = "Segoe UI"

# Calibrated DPI-aware point sizes (comfortable, readable scale without crowding)
TYPOGRAPHY = {
    "page_title": (FONT_FAMILY, 18, "bold"),
    "section_title": (FONT_FAMILY, 13, "bold"),
    "card_title": (FONT_FAMILY, 11, "bold"),
    "sidebar_brand": (FONT_FAMILY, 12, "bold"),
    "stat_number": (FONT_FAMILY, 16, "bold"),
    "stat_status": (FONT_FAMILY, 12, "bold"),
    "form_label": (FONT_FAMILY, 10, "bold"),
    "label_upper": (FONT_FAMILY, 8, "bold"),
    "body": (FONT_FAMILY, 9),
    "body_medium": (FONT_FAMILY, 9, "bold"),
    "table": (FONT_FAMILY, 9),
    "table_heading": (FONT_FAMILY, 9, "bold"),
    "caption": (FONT_FAMILY, 8),
    "caption_bold": (FONT_FAMILY, 8, "bold"),
    "button": (FONT_FAMILY, 9, "bold"),
    "nav": (FONT_FAMILY, 10, "bold"),
    "nav_active": (FONT_FAMILY, 10, "bold"),
    "topbar": (FONT_FAMILY, 10, "bold"),
}

SPACING = {
    "unit": 8,
    "page_pad": 24,
    "card_pad": 20,
    "card_gap": 24,
    "card_radius": 12,
    "button_radius": 8,
    "input_radius": 8,
    "sidebar_width": 308,
    "sidebar_collapsed": 76,
    "topbar_height": 74,
    "collapse_breakpoint": 1100,
    "max_content_width": 1320,
}


def get_tokens(dark_mode=False):
    """Return a copy of the active theme token dictionary."""
    return dict(DARK_TOKENS if dark_mode else LIGHT_TOKENS)
