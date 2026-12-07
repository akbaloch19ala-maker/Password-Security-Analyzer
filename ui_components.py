"""Reusable Linear/Stripe/Vercel-style UI components for Password Security Analyzer.

Components strictly consume design tokens from `theme.py` (zero hardcoded colors).
Includes: Card, Button, Badge, StatCard, FeatureCard, EmptyState, ProgressBar,
StrengthMeter, DistributionChart, Sidebar, Topbar, and 1.75px Lucide-style icons.
"""

import tkinter as tk
import tkinter.font as tkfont
from PIL import Image, ImageDraw, ImageFilter, ImageTk

from theme import LIGHT_TOKENS, SPACING, TYPOGRAPHY


def _hex_to_rgba(hex_color, alpha=255):
    """Convert '#RRGGBB' hex string to an (R, G, B, A) tuple."""
    h = hex_color.lstrip("#")
    return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4)) + (alpha,)


def make_lucide_icon(name, color, size=18, stroke=1.75):
    """Render crisp 4x-supersampled Lucide-style stroke icons."""
    scale = 4
    s = size * scale
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    c = _hex_to_rgba(color, 255)
    lw = max(2, int(round(stroke * scale * (size / 18.0))))

    if name == "dashboard":
        g = s * 0.14
        b = (s - 3 * g) / 2.0
        r = s * 0.08
        for rx in (g, 2 * g + b):
            for ry in (g, 2 * g + b):
                d.rounded_rectangle([rx, ry, rx + b, ry + b], radius=r, outline=c, width=lw)
    elif name == "shield":
        pts = [
            (s * 0.50, s * 0.10),
            (s * 0.84, s * 0.24),
            (s * 0.80, s * 0.58),
            (s * 0.50, s * 0.90),
            (s * 0.20, s * 0.58),
            (s * 0.16, s * 0.24),
        ]
        d.polygon(pts, outline=c, width=lw)
    elif name == "shield-check":
        pts = [
            (s * 0.50, s * 0.10),
            (s * 0.84, s * 0.24),
            (s * 0.80, s * 0.58),
            (s * 0.50, s * 0.90),
            (s * 0.20, s * 0.58),
            (s * 0.16, s * 0.24),
        ]
        d.polygon(pts, outline=c, width=lw)
        d.line([(s * 0.35, s * 0.51), (s * 0.46, s * 0.62), (s * 0.67, s * 0.39)], fill=c, width=lw)
    elif name == "layers":
        d.rounded_rectangle([s * 0.14, s * 0.20, s * 0.64, s * 0.68], radius=s * 0.10, outline=c, width=lw)
        d.rounded_rectangle([s * 0.36, s * 0.36, s * 0.86, s * 0.84], radius=s * 0.10, outline=c, width=lw)
    elif name == "lightbulb":
        d.arc([s * 0.24, s * 0.12, s * 0.76, s * 0.64], start=150, end=390, fill=c, width=lw)
        d.line([(s * 0.36, s * 0.60), (s * 0.38, s * 0.72), (s * 0.62, s * 0.72), (s * 0.64, s * 0.60)], fill=c, width=lw)
        d.line([(s * 0.41, s * 0.84), (s * 0.59, s * 0.84)], fill=c, width=lw)
    elif name == "info":
        d.ellipse([s * 0.14, s * 0.14, s * 0.86, s * 0.86], outline=c, width=lw)
        d.ellipse([s * 0.46, s * 0.28, s * 0.54, s * 0.36], fill=c)
        d.line([(s * 0.50, s * 0.45), (s * 0.50, s * 0.71)], fill=c, width=lw)
    elif name == "lock":
        d.arc([s * 0.30, s * 0.14, s * 0.70, s * 0.54], start=180, end=360, fill=c, width=lw)
        d.rounded_rectangle([s * 0.20, s * 0.42, s * 0.80, s * 0.86], radius=s * 0.10, outline=c, width=lw)
    elif name == "search":
        d.ellipse([s * 0.15, s * 0.15, s * 0.69, s * 0.69], outline=c, width=lw)
        d.line([(s * 0.62, s * 0.62), (s * 0.85, s * 0.85)], fill=c, width=lw)
    elif name == "bell":
        d.arc([s * 0.24, s * 0.16, s * 0.76, s * 0.72], start=180, end=360, fill=c, width=lw)
        d.line([(s * 0.24, s * 0.44), (s * 0.18, s * 0.70), (s * 0.82, s * 0.70), (s * 0.76, s * 0.44)], fill=c, width=lw)
        d.arc([s * 0.41, s * 0.70, s * 0.59, s * 0.86], start=0, end=180, fill=c, width=lw)
    elif name == "eye":
        d.arc([s * 0.12, s * 0.24, s * 0.88, s * 0.76], start=195, end=345, fill=c, width=lw)
        d.arc([s * 0.12, s * 0.24, s * 0.88, s * 0.76], start=15, end=165, fill=c, width=lw)
        d.ellipse([s * 0.38, s * 0.38, s * 0.62, s * 0.62], outline=c, width=lw)
    elif name == "eye-off":
        d.arc([s * 0.12, s * 0.24, s * 0.88, s * 0.76], start=195, end=345, fill=c, width=lw)
        d.arc([s * 0.12, s * 0.24, s * 0.88, s * 0.76], start=15, end=165, fill=c, width=lw)
        d.line([(s * 0.18, s * 0.18), (s * 0.82, s * 0.82)], fill=c, width=lw)
    elif name == "check":
        d.line([(s * 0.20, s * 0.52), (s * 0.42, s * 0.74), (s * 0.80, s * 0.28)], fill=c, width=lw)
    elif name == "x":
        d.line([(s * 0.24, s * 0.24), (s * 0.76, s * 0.76)], fill=c, width=lw)
        d.line([(s * 0.76, s * 0.24), (s * 0.24, s * 0.76)], fill=c, width=lw)
    elif name == "key":
        d.ellipse([s * 0.14, s * 0.28, s * 0.50, s * 0.64], outline=c, width=lw)
        d.line([(s * 0.50, s * 0.46), (s * 0.86, s * 0.46)], fill=c, width=lw)
        d.line([(s * 0.70, s * 0.46), (s * 0.70, s * 0.64)], fill=c, width=lw)
        d.line([(s * 0.84, s * 0.46), (s * 0.84, s * 0.60)], fill=c, width=lw)
    elif name == "bar-chart":
        d.line([(s * 0.24, s * 0.80), (s * 0.24, s * 0.48)], fill=c, width=lw)
        d.line([(s * 0.50, s * 0.80), (s * 0.50, s * 0.24)], fill=c, width=lw)
        d.line([(s * 0.76, s * 0.80), (s * 0.76, s * 0.56)], fill=c, width=lw)
    elif name == "alert":
        d.polygon([(s * 0.50, s * 0.14), (s * 0.88, s * 0.84), (s * 0.12, s * 0.84)], outline=c, width=lw)
        d.line([(s * 0.50, s * 0.40), (s * 0.50, s * 0.60)], fill=c, width=lw)
        d.ellipse([s * 0.46, s * 0.69, s * 0.54, s * 0.77], fill=c)
    elif name == "moon":
        d.arc([s * 0.18, s * 0.18, s * 0.82, s * 0.82], start=45, end=270, fill=c, width=lw)
        d.arc([s * 0.34, s * 0.12, s * 0.86, s * 0.66], start=90, end=235, fill=c, width=lw)
    elif name == "sun":
        d.ellipse([s * 0.32, s * 0.32, s * 0.68, s * 0.68], outline=c, width=lw)
        for dx, dy in [(0, -1), (0, 1), (-1, 0), (1, 0), (-0.7, -0.7), (0.7, -0.7), (-0.7, 0.7), (0.7, 0.7)]:
            d.line(
                [(s * (0.5 + dx * 0.28), s * (0.5 + dy * 0.28)), (s * (0.5 + dx * 0.38), s * (0.5 + dy * 0.38))],
                fill=c,
                width=lw,
            )
    else:
        d.ellipse([s * 0.25, s * 0.25, s * 0.75, s * 0.75], outline=c, width=lw)

    return ImageTk.PhotoImage(img.resize((size, size), Image.Resampling.LANCZOS))


def make_tinted_icon_box(icon_name, bg_hex, icon_hex, size=36, radius=9, icon_size=18):
    """Render a soft tinted rounded square containing a centered Lucide icon."""
    scale = 4
    s = size * scale
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, s - 1, s - 1], radius=radius * scale, fill=_hex_to_rgba(bg_hex, 255))

    # Draw icon centered inside box
    ic_s = icon_size * scale
    ic_img = Image.new("RGBA", (ic_s, ic_s), (0, 0, 0, 0))
    idraw = ImageDraw.Draw(ic_img)
    c = _hex_to_rgba(icon_hex, 255)
    lw = max(2, int(round(1.75 * scale * (icon_size / 18.0))))

    if icon_name == "shield":
        pts = [
            (ic_s * 0.50, ic_s * 0.10),
            (ic_s * 0.84, ic_s * 0.24),
            (ic_s * 0.80, ic_s * 0.58),
            (ic_s * 0.50, ic_s * 0.90),
            (ic_s * 0.20, ic_s * 0.58),
            (ic_s * 0.16, ic_s * 0.24),
        ]
        idraw.polygon(pts, outline=c, width=lw)
    elif icon_name == "shield-check":
        pts = [
            (ic_s * 0.50, ic_s * 0.10),
            (ic_s * 0.84, ic_s * 0.24),
            (ic_s * 0.80, ic_s * 0.58),
            (ic_s * 0.50, ic_s * 0.90),
            (ic_s * 0.20, ic_s * 0.58),
            (ic_s * 0.16, ic_s * 0.24),
        ]
        idraw.polygon(pts, outline=c, width=lw)
        idraw.line([(ic_s * 0.35, ic_s * 0.51), (ic_s * 0.46, ic_s * 0.62), (ic_s * 0.67, ic_s * 0.39)], fill=c, width=lw)
    elif icon_name == "layers":
        idraw.rounded_rectangle([ic_s * 0.14, ic_s * 0.20, ic_s * 0.64, ic_s * 0.68], radius=ic_s * 0.10, outline=c, width=lw)
        idraw.rounded_rectangle([ic_s * 0.36, ic_s * 0.36, ic_s * 0.86, ic_s * 0.84], radius=ic_s * 0.10, outline=c, width=lw)
    elif icon_name == "key":
        idraw.ellipse([ic_s * 0.14, ic_s * 0.28, ic_s * 0.50, ic_s * 0.64], outline=c, width=lw)
        idraw.line([(ic_s * 0.50, ic_s * 0.46), (ic_s * 0.86, ic_s * 0.46)], fill=c, width=lw)
        idraw.line([(ic_s * 0.70, ic_s * 0.46), (ic_s * 0.70, ic_s * 0.64)], fill=c, width=lw)
        idraw.line([(ic_s * 0.84, ic_s * 0.46), (ic_s * 0.84, ic_s * 0.60)], fill=c, width=lw)
    elif icon_name == "alert":
        idraw.polygon([(ic_s * 0.50, ic_s * 0.14), (ic_s * 0.88, ic_s * 0.84), (ic_s * 0.12, ic_s * 0.84)], outline=c, width=lw)
        idraw.line([(ic_s * 0.50, ic_s * 0.40), (ic_s * 0.50, ic_s * 0.60)], fill=c, width=lw)
        idraw.ellipse([ic_s * 0.46, ic_s * 0.69, ic_s * 0.54, ic_s * 0.77], fill=c)
    elif icon_name == "bar-chart":
        idraw.line([(ic_s * 0.24, ic_s * 0.80), (ic_s * 0.24, ic_s * 0.48)], fill=c, width=lw)
        idraw.line([(ic_s * 0.50, ic_s * 0.80), (ic_s * 0.50, ic_s * 0.24)], fill=c, width=lw)
        idraw.line([(ic_s * 0.76, ic_s * 0.80), (ic_s * 0.76, ic_s * 0.56)], fill=c, width=lw)
    elif icon_name == "lock":
        idraw.arc([ic_s * 0.30, ic_s * 0.14, ic_s * 0.70, ic_s * 0.54], start=180, end=360, fill=c, width=lw)
        idraw.rounded_rectangle([ic_s * 0.20, ic_s * 0.42, ic_s * 0.80, ic_s * 0.86], radius=ic_s * 0.10, outline=c, width=lw)
    elif icon_name == "lightbulb":
        idraw.arc([ic_s * 0.24, ic_s * 0.12, ic_s * 0.76, ic_s * 0.64], start=150, end=390, fill=c, width=lw)
        idraw.line([(ic_s * 0.36, ic_s * 0.60), (ic_s * 0.38, ic_s * 0.72), (ic_s * 0.62, ic_s * 0.72), (ic_s * 0.64, ic_s * 0.60)], fill=c, width=lw)
        idraw.line([(ic_s * 0.41, ic_s * 0.84), (ic_s * 0.59, ic_s * 0.84)], fill=c, width=lw)
    else:
        idraw.ellipse([ic_s * 0.2, ic_s * 0.2, ic_s * 0.8, ic_s * 0.8], outline=c, width=lw)

    offset = (s - ic_s) // 2
    img.alpha_composite(ic_img, (offset, offset))
    return ImageTk.PhotoImage(img.resize((size, size), Image.Resampling.LANCZOS))


class Card(tk.Frame):
    """Elevated 12px-rounded surface card with subtle shadow and hover elevation."""

    _image_cache = {}

    def __init__(
        self,
        parent,
        tokens=LIGHT_TOKENS,
        pad=SPACING["card_pad"],
        hover_lift=True,
        radius=SPACING["card_radius"],
    ):
        """Initialize card surface, subtle elevation, and inner body frame."""
        super().__init__(parent, bg=tokens["bg"], bd=0, highlightthickness=0)
        self.tokens = tokens
        self.radius = radius
        self.hover_lift = hover_lift
        self.margin = 6
        self._hovered = False
        self._last_size = (0, 0)
        self._photo = None

        self._bg_label = tk.Label(self, bg=tokens["bg"], bd=0, highlightthickness=0)
        self._bg_label.place(x=0, y=0, relwidth=1, relheight=1)

        self.body = tk.Frame(self, bg=tokens["surface"], bd=0, highlightthickness=0)
        m = self.margin
        self.body.pack(fill="both", expand=True, padx=m + pad, pady=(m - 1 + pad, m + 2 + pad))

        self.bind("<Configure>", self._on_resize)
        if hover_lift:
            self.bind("<Enter>", self._on_enter)
            self.bind("<Leave>", self._on_leave)

    def _on_enter(self, _e):
        if not self._hovered:
            self._hovered = True
            self._refresh_bg()

    def _on_leave(self, _e):
        # Only reset hover if pointer actually left card bounds
        x, y = self.winfo_pointerxy()
        rx, ry = self.winfo_rootx(), self.winfo_rooty()
        if not (rx <= x <= rx + self.winfo_width() and ry <= y <= ry + self.winfo_height()):
            self._hovered = False
            self._refresh_bg()

    def _on_resize(self, event):
        w, h = event.width, event.height
        if w < 24 or h < 24 or (w, h) == self._last_size:
            return
        self._last_size = (w, h)
        self._refresh_bg()

    def _refresh_bg(self):
        w, h = self._last_size
        if w < 24 or h < 24:
            return
        t = self.tokens
        key = (w, h, t["bg"], t["surface"], t["border"], self.radius, self._hovered)
        if key not in Card._image_cache:
            if len(Card._image_cache) > 180:
                Card._image_cache.clear()
            Card._image_cache[key] = self._render(w, h)
        self._photo = Card._image_cache[key]
        self._bg_label.configure(image=self._photo)
        self._bg_label.lower()

    def _render(self, w, h):
        """Render subtle Stripe/Linear elevation shadow and crisp 1px #E2E8F0 border."""
        t = self.tokens
        scale = 2
        sw, sh = w * scale, h * scale
        m = self.margin * scale
        r = self.radius * scale
        srgb = t["shadow_rgb"]

        base = Image.new("RGBA", (sw, sh), _hex_to_rgba(t["bg"], 255))

        # Subtle layered shadow matching 0 4px 12px rgba(15,23,42,.06) / hover .10
        sh_layer = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
        sd = ImageDraw.Draw(sh_layer)
        alpha = 26 if self._hovered else 15
        y_off = 3 * scale if self._hovered else 2 * scale
        sd.rounded_rectangle(
            [m, m + y_off, sw - m, sh - m + y_off],
            radius=r,
            fill=(srgb[0], srgb[1], srgb[2], alpha),
        )
        sh_layer = sh_layer.filter(ImageFilter.GaussianBlur(radius=(5 if self._hovered else 4) * scale))
        base = Image.alpha_composite(base, sh_layer)

        # Card surface (lifted 2px visually on hover)
        lift = 2 * scale if self._hovered else 0
        card_layer = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
        cd = ImageDraw.Draw(card_layer)
        cd.rounded_rectangle(
            [m, max(1, m - lift), sw - m, sh - m - lift],
            radius=r,
            fill=_hex_to_rgba(t["surface"], 255),
            outline=_hex_to_rgba(t["border"], 255),
            width=scale,
        )
        combined = Image.alpha_composite(base, card_layer)
        return ImageTk.PhotoImage(combined.resize((w, h), Image.Resampling.LANCZOS))


class Button(tk.Label):
    """Accessible rounded button with content-based width measurement and zero clipping."""

    def __init__(
        self,
        parent,
        text,
        command,
        tokens=LIGHT_TOKENS,
        variant="primary",
        bg_parent=None,
        width=None,
        height=42,
        pad_x=20,
        radius=SPACING["button_radius"],
        font=TYPOGRAPHY["button"],
    ):
        """Build interactive button with auto-measured width, hover, pressed, and focus states."""
        parent_bg = bg_parent or tokens["surface"]
        super().__init__(
            parent,
            bg=parent_bg,
            bd=0,
            highlightthickness=0,
            cursor="hand2",
            takefocus=1,
        )
        self.tokens = tokens
        self.variant = variant
        self._text = text
        self._command = command
        self._bg_parent = parent_bg
        self._min_width = width
        self._min_height = height
        self._pad_x = pad_x
        self._radius = radius
        self._font = font
        self._state = "normal"

        self._measure_dimensions()
        self._build_images()
        self._sync()

        self.bind("<Enter>", lambda _e: self._set_state("hover"))
        self.bind("<Leave>", lambda _e: self._set_state("normal"))
        self.bind("<ButtonPress-1>", lambda _e: self._set_state("pressed"))
        self.bind("<ButtonRelease-1>", self._on_release)
        self.bind("<FocusIn>", lambda _e: self._set_state("focus"))
        self.bind("<FocusOut>", lambda _e: self._set_state("normal"))
        self.bind("<Return>", lambda _e: self._invoke())
        self.bind("<space>", lambda _e: self._invoke())

    def _measure_dimensions(self):
        """Calculate button width and height from actual rendered font metrics."""
        measured_font = tkfont.Font(root=self.winfo_toplevel(), font=self._font)
        text_w = measured_font.measure(self._text)
        text_h = measured_font.metrics("linespace")
        # Add 4px for the 2px inset on left/right so inner horizontal padding is full _pad_x
        content_w = text_w + (2 * self._pad_x) + 4
        min_w = int(self._min_width) if self._min_width else 0
        self._width = max(min_w, content_w)

        if self.variant == "link":
            min_h = int(self._min_height) if self._min_height else 34
            self._height = max(min_h, text_h + 10)
        else:
            min_h = int(self._min_height) if self._min_height else 42
            self._height = max(min_h, text_h + 16, 40)

    def _build_images(self):
        self._imgs = {
            "normal": self._render_state("normal"),
            "hover": self._render_state("hover"),
            "pressed": self._render_state("pressed"),
            "focus": self._render_state("focus"),
        }

    def _fg_color(self):
        t = self.tokens
        if self.variant == "primary":
            return t["text_on_primary"]
        if self.variant in ("outline", "link"):
            return t["primary"]
        if self.variant == "danger":
            return t["danger"]
        return t["text_heading"]

    def _render_state(self, state):
        t = self.tokens
        scale = 2
        sw, sh = self._width * scale, self._height * scale
        img = Image.new("RGBA", (sw, sh), _hex_to_rgba(self._bg_parent, 255))
        d = ImageDraw.Draw(img)

        inset = 3 * scale if state == "pressed" else 2 * scale
        r = self._radius * scale

        if self.variant == "link":
            if state == "hover":
                d.rounded_rectangle(
                    [inset, inset, sw - inset, sh - inset],
                    radius=r,
                    fill=_hex_to_rgba(t["primary_tint"], 255),
                )
            return ImageTk.PhotoImage(img.resize((self._width, self._height), Image.Resampling.LANCZOS))

        if state == "focus":
            d.rounded_rectangle(
                [0, 0, sw - 1, sh - 1],
                radius=r + 2 * scale,
                outline=_hex_to_rgba(t["primary_focus"], 190),
                width=2 * scale,
            )

        if self.variant == "primary":
            fill_hex = (
                t["primary"]
                if state in ("normal", "focus")
                else (t["primary_hover"] if state == "hover" else t["primary_pressed"])
            )
            d.rounded_rectangle(
                [inset, inset, sw - inset, sh - inset],
                radius=r,
                fill=_hex_to_rgba(fill_hex, 255),
            )
        elif self.variant == "outline":
            fill = t["primary_tint"] if state in ("hover", "pressed") else t["surface"]
            d.rounded_rectangle(
                [inset, inset, sw - inset, sh - inset],
                radius=r,
                fill=_hex_to_rgba(fill, 255),
                outline=_hex_to_rgba(t["primary"], 255),
                width=scale,
            )
        elif self.variant == "danger":
            fill = t["danger_bg"] if state in ("hover", "pressed") else t["surface"]
            d.rounded_rectangle(
                [inset, inset, sw - inset, sh - inset],
                radius=r,
                fill=_hex_to_rgba(fill, 255),
                outline=_hex_to_rgba(t["danger"], 255),
                width=scale,
            )
        else:  # ghost
            fill = t["surface_hover"] if state in ("hover", "pressed") else t["surface"]
            d.rounded_rectangle(
                [inset, inset, sw - inset, sh - inset],
                radius=r,
                fill=_hex_to_rgba(fill, 255),
                outline=_hex_to_rgba(t["border_strong"], 255),
                width=scale,
            )

        return ImageTk.PhotoImage(img.resize((self._width, self._height), Image.Resampling.LANCZOS))

    def _set_state(self, state):
        self._state = state
        self._sync()

    def _sync(self):
        self.configure(
            image=self._imgs[self._state],
            text=self._text,
            compound="center",
            fg=self._fg_color(),
            font=self._font,
            width=self._width,
            height=self._height,
        )

    def set_text(self, new_text):
        self._text = new_text
        old_size = (self._width, self._height)
        self._measure_dimensions()
        if (self._width, self._height) != old_size:
            self._build_images()
        self._sync()

    def _invoke(self):
        if callable(self._command):
            self._command()

    def _on_release(self, event):
        self._set_state("hover")
        if 0 <= event.x <= self.winfo_width() and 0 <= event.y <= self.winfo_height():
            self._invoke()


class Badge(tk.Label):
    """Minimal pill badge strictly styled from design tokens."""

    def __init__(self, parent, text, tokens=LIGHT_TOKENS, tone="neutral"):
        """Tone can be 'neutral', 'primary', 'success', 'warning', or 'danger'."""
        super().__init__(parent, font=TYPOGRAPHY["caption_bold"], padx=10, pady=3, bd=0)
        self.tokens = tokens
        self.set_badge(text, tone)

    def set_badge(self, text, tone="neutral"):
        t = self.tokens
        styles = {
            "neutral": (t["neutral_badge_fg"], t["neutral_badge_bg"]),
            "primary": (t["primary"], t["primary_tint"]),
            "success": (t["success"], t["success_bg"]),
            "warning": (t["warning"], t["warning_bg"]),
            "danger": (t["danger"], t["danger_bg"]),
        }
        fg, bg = styles.get(tone, styles["neutral"])
        self.configure(text=text, fg=fg, bg=bg)


class ProgressBar(tk.Canvas):
    """Slim 8px animated rounded progress bar (unique vs shared)."""

    def __init__(self, parent, tokens=LIGHT_TOKENS, height=8):
        super().__init__(parent, height=height, bg=tokens["surface"], bd=0, highlightthickness=0)
        self.tokens = tokens
        self._target_unique = 0.0
        self._target_shared = 0.0
        self._cur_unique = 0.0
        self._cur_shared = 0.0
        self._anim_id = None
        self.bind("<Configure>", lambda _e: self._draw())

    def set_ratios(self, unique_ratio, shared_ratio):
        """Animate smoothly toward new unique and shared ratios (0.0 - 1.0)."""
        self._target_unique = max(0.0, min(1.0, float(unique_ratio)))
        self._target_shared = max(0.0, min(1.0, float(shared_ratio)))
        if self._anim_id:
            self.after_cancel(self._anim_id)
        self._step_animation()

    def _step_animation(self):
        du = self._target_unique - self._cur_unique
        ds = self._target_shared - self._cur_shared
        if abs(du) < 0.01 and abs(ds) < 0.01:
            self._cur_unique = self._target_unique
            self._cur_shared = self._target_shared
            self._draw()
            self._anim_id = None
            return
        self._cur_unique += du * 0.35
        self._cur_shared += ds * 0.35
        self._draw()
        self._anim_id = self.after(16, self._step_animation)

    def _rounded_rect(self, x0, y0, x1, y1, fill):
        h = y1 - y0
        if x1 - x0 <= h:
            self.create_oval(x0, y0, x1, y1, fill=fill, outline="")
            return
        r = h / 2.0
        self.create_oval(x0, y0, x0 + h, y1, fill=fill, outline="")
        self.create_rectangle(x0 + r, y0, x1 - r, y1, fill=fill, outline="")
        self.create_oval(x1 - h, y0, x1, y1, fill=fill, outline="")

    def _draw(self):
        t = self.tokens
        self.delete("all")
        w = max(self.winfo_width(), 120)
        h = max(self.winfo_height(), 8)
        self._rounded_rect(0, 0, w, h, t["chart_track"])

        total = self._cur_unique + self._cur_shared
        if total <= 0.005:
            return
        uw = int(self._cur_unique * w)
        if uw > 2:
            self._rounded_rect(0, 0, uw, h, t["success"])
        if self._cur_shared > 0.005:
            sx = max(0, uw)
            self._rounded_rect(sx, 0, w, h, t["danger"])


class StrengthMeter(tk.Canvas):
    """Animated 5-segment horizontal strength meter (red / amber / green)."""

    def __init__(self, parent, tokens=LIGHT_TOKENS, height=10):
        super().__init__(parent, height=height, bg=tokens["surface"], bd=0, highlightthickness=0)
        self.tokens = tokens
        self._target_score = 0.0
        self._cur_score = 0.0
        self._anim_id = None
        self.bind("<Configure>", lambda _e: self._draw())

    def set_score(self, score):
        """Smoothly animate strength segments toward `score` (0 - 100)."""
        self._target_score = max(0.0, min(100.0, float(score)))
        if self._anim_id:
            self.after_cancel(self._anim_id)
        self._animate()

    def _animate(self):
        diff = self._target_score - self._cur_score
        if abs(diff) < 1.0:
            self._cur_score = self._target_score
            self._draw()
            self._anim_id = None
            return
        self._cur_score += diff * 0.35
        self._draw()
        self._anim_id = self.after(16, self._animate)

    def _segment_color(self, score):
        t = self.tokens
        if score < 50:
            return t["danger"]
        if score < 85:
            return t["warning"]
        return t["success"]

    def _draw(self):
        t = self.tokens
        self.delete("all")
        w = max(self.winfo_width(), 200)
        h = max(self.winfo_height(), 10)
        segments = 5
        gap = 6
        seg_w = (w - gap * (segments - 1)) / segments

        active_segments = 0
        if self._cur_score > 0:
            active_segments = max(1, min(segments, int((self._cur_score / 100.0) * segments + 0.45)))
        active_color = self._segment_color(self._cur_score)

        for i in range(segments):
            x0 = i * (seg_w + gap)
            x1 = x0 + seg_w
            fill = active_color if i < active_segments else t["chart_track"]
            r = h / 2.0
            self.create_oval(x0, 0, x0 + h, h, fill=fill, outline="")
            self.create_rectangle(x0 + r, 0, x1 - r, h, fill=fill, outline="")
            self.create_oval(x1 - h, 0, x1, h, fill=fill, outline="")


class EmptyState(tk.Frame):
    """Minimal centered empty state with soft icon circle, title, caption, and optional link."""

    def __init__(
        self,
        parent,
        tokens,
        icon_name,
        title,
        subtitle,
        action_text=None,
        on_action=None,
    ):
        super().__init__(parent, bg=tokens["surface"])
        self.tokens = tokens
        self._icon = make_tinted_icon_box(
            icon_name, tokens["primary_tint"], tokens["primary"], size=44, radius=22, icon_size=20
        )

        inner = tk.Frame(self, bg=tokens["surface"])
        inner.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(inner, image=self._icon, bg=tokens["surface"]).pack(pady=(0, 8))
        tk.Label(
            inner,
            text=title,
            font=TYPOGRAPHY["body_medium"],
            fg=tokens["text_heading"],
            bg=tokens["surface"],
        ).pack()
        tk.Label(
            inner,
            text=subtitle,
            font=TYPOGRAPHY["caption"],
            fg=tokens["text_muted"],
            bg=tokens["surface"],
            wraplength=260,
            justify="center",
        ).pack(pady=(2, 8 if action_text else 0))

        if action_text and on_action:
            Button(
                inner,
                text=action_text,
                command=on_action,
                tokens=tokens,
                variant="link",
                bg_parent=tokens["surface"],
                width=None,
                height=34,
                pad_x=14,
                font=TYPOGRAPHY["caption_bold"],
            ).pack()


class StatCard(Card):
    """Clean KPI card: 36px tinted icon, uppercase label, 30px/600 value, muted caption."""

    def __init__(self, parent, tokens, icon_name, label, value, caption, show_status_dot=False):
        super().__init__(parent, tokens=tokens, pad=SPACING["card_pad"], hover_lift=True)
        self.tokens = tokens
        self._icon = make_tinted_icon_box(
            icon_name, tokens["primary_tint"], tokens["primary"], size=36, radius=9, icon_size=18
        )

        top = tk.Frame(self.body, bg=tokens["surface"])
        top.pack(fill="x", pady=(0, 12))

        tk.Label(top, image=self._icon, bg=tokens["surface"]).pack(side="left")

        self.status_badge = None
        if show_status_dot:
            self.status_badge = Badge(top, "Idle", tokens=tokens, tone="neutral")
            self.status_badge.pack(side="right", anchor="n")

        tk.Label(
            self.body,
            text=label.upper(),
            font=TYPOGRAPHY["label_upper"],
            fg=tokens["text_label"],
            bg=tokens["surface"],
            wraplength=195,
            justify="left",
            anchor="w",
        ).pack(anchor="w")

        val_font = TYPOGRAPHY["stat_status"] if show_status_dot else TYPOGRAPHY["stat_number"]
        self.value_label = tk.Label(
            self.body,
            text=value,
            font=val_font,
            fg=tokens["text_heading"],
            bg=tokens["surface"],
            anchor="w",
        )
        self.value_label.pack(anchor="w", pady=(4, 2))

        self.caption_label = tk.Label(
            self.body,
            text=caption,
            font=TYPOGRAPHY["caption"],
            fg=tokens["text_body"],
            bg=tokens["surface"],
            anchor="w",
        )
        self.caption_label.pack(anchor="w")


class FeatureCard(Card):
    """Feature launch card with tinted icon, title, 1-line description, status, and CTA."""

    def __init__(
        self,
        parent,
        tokens,
        icon_name,
        title,
        description,
        status_text,
        button_text,
        button_variant,
        on_click,
    ):
        super().__init__(parent, tokens=tokens, pad=SPACING["card_pad"], hover_lift=True)
        self.tokens = tokens
        self._icon = make_tinted_icon_box(
            icon_name, tokens["primary_tint"], tokens["primary"], size=40, radius=10, icon_size=20
        )

        head = tk.Frame(self.body, bg=tokens["surface"])
        head.pack(fill="x", pady=(0, 8))

        tk.Label(head, image=self._icon, bg=tokens["surface"]).pack(side="left", padx=(0, 12))

        tk.Label(
            head,
            text=title,
            font=TYPOGRAPHY["card_title"],
            fg=tokens["text_heading"],
            bg=tokens["surface"],
            anchor="w",
        ).pack(side="left", anchor="w")

        tk.Label(
            self.body,
            text=description,
            font=TYPOGRAPHY["body"],
            fg=tokens["text_body"],
            bg=tokens["surface"],
            wraplength=760,
            justify="left",
            anchor="w",
        ).pack(anchor="w", pady=(0, 14))

        footer = tk.Frame(self.body, bg=tokens["surface"])
        footer.pack(fill="x")

        self.status_label = tk.Label(
            footer,
            text=status_text,
            font=TYPOGRAPHY["body"],
            fg=tokens["text_body"],
            bg=tokens["surface"],
            anchor="w",
        )
        self.status_label.pack(side="left")

        Button(
            footer,
            text=button_text,
            command=on_click,
            tokens=tokens,
            variant=button_variant,
            bg_parent=tokens["surface"],
            width=None,
            height=42,
        ).pack(side="right")


class DistributionChart(tk.Canvas):
    """5-bucket rounded vertical bar chart (Very Weak, Weak, Fair, Strong, Very Strong)."""

    def __init__(self, parent, tokens=LIGHT_TOKENS, height=160):
        super().__init__(parent, height=height, bg=tokens["surface"], bd=0, highlightthickness=0)
        self.tokens = tokens
        self._buckets = [0, 0, 0, 0, 0]
        self.bind("<Configure>", lambda _e: self._draw())

    def set_history(self, strength_history):
        buckets = [0, 0, 0, 0, 0]
        for item in strength_history or []:
            score = int(item.get("score", 0))
            if score < 25:
                buckets[0] += 1
            elif score < 50:
                buckets[1] += 1
            elif score < 70:
                buckets[2] += 1
            elif score < 90:
                buckets[3] += 1
            else:
                buckets[4] += 1
        self._buckets = buckets
        self._draw()

    def _pill_bar(self, x0, y0, x1, y1, color):
        bw = x1 - x0
        if y1 - y0 <= bw:
            self.create_oval(x0, y0, x1, y1, fill=color, outline="")
            return
        r = bw / 2.0
        self.create_oval(x0, y0, x1, y0 + bw, fill=color, outline="")
        self.create_rectangle(x0, y0 + r, x1, y1 - r, fill=color, outline="")
        self.create_oval(x0, y1 - bw, x1, y1, fill=color, outline="")

    def _draw(self):
        t = self.tokens
        self.delete("all")
        w = max(self.winfo_width(), 280)
        h = max(self.winfo_height(), 140)

        labels = ["Very Weak", "Weak", "Fair", "Strong", "Very Strong"]
        colors = [
            t["chart_very_weak"],
            t["chart_weak"],
            t["chart_fair"],
            t["chart_strong"],
            t["chart_very_strong"],
        ]

        pad_x = 24
        top_y = 22
        bottom_y = h - 30
        plot_h = bottom_y - top_y
        max_val = max(max(self._buckets), 1)

        # Subtle horizontal baselines
        for frac in (0.5, 1.0):
            gy = bottom_y - frac * plot_h
            self.create_line(pad_x, gy, w - pad_x, gy, fill=t["border"], dash=(2, 3))
        self.create_line(pad_x, bottom_y, w - pad_x, bottom_y, fill=t["border"])

        slot_w = (w - 2 * pad_x) / len(labels)
        bar_w = min(26, max(16, int(slot_w * 0.34)))

        for i, (label, val, col) in enumerate(zip(labels, self._buckets, colors)):
            cx = pad_x + i * slot_w + slot_w / 2.0
            x0, x1 = cx - bar_w / 2.0, cx + bar_w / 2.0
            self._pill_bar(x0, top_y, x1, bottom_y, t["chart_track"])

            if val > 0:
                bh = max(bar_w, (val / max_val) * plot_h)
                self._pill_bar(x0, bottom_y - bh, x1, bottom_y, col)
                self.create_text(
                    cx,
                    bottom_y - bh - 10,
                    text=str(val),
                    font=TYPOGRAPHY["caption_bold"],
                    fill=t["text_heading"],
                )

            self.create_text(
                cx,
                bottom_y + 15,
                text=label,
                font=TYPOGRAPHY["caption"],
                fill=t["text_heading"],
            )


class Sidebar(tk.Frame):
    """White 240px navigation sidebar (collapses to 72px icons under 1100px width)."""

    NAV_ITEMS = [
        ("dashboard", "Dashboard", "dashboard"),
        ("security_center", "Password Security Center", "shield-check"),
        ("tips", "Security Tips", "lightbulb"),
        ("about", "About", "info"),
    ]

    def __init__(self, parent, tokens, on_navigate):
        super().__init__(
            parent,
            bg=tokens["surface"],
            width=SPACING["sidebar_width"],
            bd=0,
            highlightthickness=0,
        )
        self.pack_propagate(False)
        self.tokens = tokens
        self.on_navigate = on_navigate
        self.collapsed = False
        self.active_key = None

        self._icons_default = {}
        self._icons_active = {}
        self._nav_rows = {}
        self._brand_logo = make_tinted_icon_box(
            "shield", tokens["primary"], tokens["text_on_primary"], size=40, radius=10, icon_size=22
        )
        self._lock_icon = make_lucide_icon("lock", tokens["text_heading"], size=16)

        self._build_ui()

    def _build_ui(self):
        t = self.tokens

        # Top brand area
        self.brand_frame = tk.Frame(self, bg=t["surface"], padx=16, pady=16)
        self.brand_frame.pack(fill="x")

        tk.Label(self.brand_frame, image=self._brand_logo, bg=t["surface"]).pack(side="left")

        self.brand_title = tk.Label(
            self.brand_frame,
            text="Password Security\nAnalyzer",
            font=TYPOGRAPHY["sidebar_brand"],
            fg=t["text_heading"],
            bg=t["surface"],
            justify="left",
            anchor="w",
        )
        self.brand_title.pack(side="left", padx=(10, 0))

        tk.Frame(self, bg=t["border"], height=1).pack(fill="x")

        # Navigation items
        nav_wrap = tk.Frame(self, bg=t["surface"], pady=12)
        nav_wrap.pack(fill="x")

        for key, label, icon_name in self.NAV_ITEMS:
            self._icons_default[key] = make_lucide_icon(icon_name, t["text_heading"], size=20)
            self._icons_active[key] = make_lucide_icon(icon_name, t["primary"], size=20)

            row = tk.Frame(nav_wrap, bg=t["surface"], height=48, cursor="hand2")
            row.pack(fill="x", padx=12, pady=2)
            row.pack_propagate(False)

            bar = tk.Frame(row, bg=t["surface"], width=3)
            bar.pack(side="left", fill="y", pady=6)

            icon_lbl = tk.Label(
                row, image=self._icons_default[key], bg=t["surface"], padx=10, cursor="hand2"
            )
            icon_lbl.pack(side="left")

            text_lbl = tk.Label(
                row,
                text=label,
                font=TYPOGRAPHY["nav"],
                fg=t["text_heading"],
                bg=t["surface"],
                anchor="w",
                cursor="hand2",
            )
            text_lbl.pack(side="left", fill="x", expand=True)

            for w in (row, bar, icon_lbl, text_lbl):
                w.bind("<Button-1>", lambda _e, k=key: self.on_navigate(k))
                w.bind("<Enter>", lambda _e, k=key: self._on_hover(k, True))
                w.bind("<Leave>", lambda _e, k=key: self._on_hover(k, False))

            self._nav_rows[key] = (row, bar, icon_lbl, text_lbl)

        # Subtle offline footer note (no large promo card)
        self.footer = tk.Frame(self, bg=t["surface"], padx=16, pady=10)
        self.footer.pack(side="bottom", fill="x")

        tk.Frame(self.footer, bg=t["border"], height=1).pack(fill="x", pady=(0, 8))

        note_row = tk.Frame(self.footer, bg=t["surface"])
        note_row.pack(fill="x")

        tk.Label(note_row, image=self._lock_icon, bg=t["surface"]).pack(side="left", anchor="n", pady=2)

        self.footer_text = tk.Label(
            note_row,
            text="100% offline. Checks run in session memory.",
            font=TYPOGRAPHY["body_medium"],
            fg=t["text_heading"],
            bg=t["surface"],
            wraplength=230,
            justify="left",
            anchor="w",
        )
        self.footer_text.pack(side="left", padx=(8, 0))

    def _on_hover(self, key, entering):
        if key == self.active_key:
            return
        t = self.tokens
        row, bar, icon_lbl, text_lbl = self._nav_rows[key]
        bg = t["surface_hover"] if entering else t["surface"]
        row.config(bg=bg)
        bar.config(bg=bg)
        icon_lbl.config(bg=bg)
        text_lbl.config(bg=bg)

    def set_active(self, active_key):
        self.active_key = active_key
        t = self.tokens
        for key, (row, bar, icon_lbl, text_lbl) in self._nav_rows.items():
            if key == active_key:
                row.config(bg=t["primary_tint"])
                bar.config(bg=t["primary"])
                icon_lbl.config(image=self._icons_active[key], bg=t["primary_tint"])
                text_lbl.config(
                    fg=t["primary"], bg=t["primary_tint"], font=TYPOGRAPHY["nav_active"]
                )
            else:
                row.config(bg=t["surface"])
                bar.config(bg=t["surface"])
                icon_lbl.config(image=self._icons_default[key], bg=t["surface"])
                text_lbl.config(fg=t["text_heading"], bg=t["surface"], font=TYPOGRAPHY["nav"])

    def set_collapsed(self, collapsed):
        """Toggle between 240px full sidebar and 72px icon-only rail."""
        if collapsed == self.collapsed:
            return
        self.collapsed = collapsed
        self.configure(width=SPACING["sidebar_collapsed"] if collapsed else SPACING["sidebar_width"])
        if collapsed:
            self.brand_title.pack_forget()
            self.footer_text.pack_forget()
            for _, _, _, text_lbl in self._nav_rows.values():
                text_lbl.pack_forget()
        else:
            self.brand_title.pack(side="left", padx=(10, 0))
            self.footer_text.pack(side="left", padx=(8, 0))
            for _, _, _, text_lbl in self._nav_rows.values():
                text_lbl.pack(side="left", fill="x", expand=True)


class Topbar(tk.Frame):
    """64px white top navigation bar with search, breadcrumb, offline pill, alerts, and user."""

    def __init__(
        self,
        parent,
        tokens,
        search_var,
        on_search,
        on_notifications,
        on_toggle_theme,
    ):
        super().__init__(parent, bg=tokens["surface"], height=SPACING["topbar_height"], bd=0)
        self.pack_propagate(False)
        self.tokens = tokens
        self.search_var = search_var
        self.on_search = on_search
        self.placeholder = "Search accounts..."

        self._search_icon = make_lucide_icon("search", tokens["text_heading"], size=18)
        self._bell_icon = make_lucide_icon("bell", tokens["text_heading"], size=20)
        self._theme_icon = make_lucide_icon(
            "sun" if tokens["mode"] == "dark" else "moon", tokens["text_heading"], size=19
        )

        self._build_ui(on_notifications, on_toggle_theme)

    def _build_ui(self, on_notifications, on_toggle_theme):
        t = self.tokens

        # Right: Offline status pill + Theme toggle + Bell + User avatar (packed first so it never clips)
        right = tk.Frame(self, bg=t["surface"])
        right.pack(side="right", padx=(12, 20))

        offline_pill = tk.Frame(right, bg=t["success_bg"], padx=10, pady=6)
        offline_pill.pack(side="left", padx=(0, 10))
        tk.Label(
            offline_pill, text="●", font=("Segoe UI", 10, "bold"), fg=t["success"], bg=t["success_bg"]
        ).pack(side="left", padx=(0, 5))
        tk.Label(
            offline_pill,
            text="Offline",
            font=TYPOGRAPHY["topbar"],
            fg=t["success"],
            bg=t["success_bg"],
        ).pack(side="left")

        # Dark/Light theme toggle icon button
        theme_btn = tk.Label(
            right,
            image=self._theme_icon,
            bg=t["surface"],
            padx=6,
            pady=6,
            cursor="hand2",
        )
        theme_btn.pack(side="left", padx=(0, 4))
        theme_btn.bind("<Button-1>", lambda _e: on_toggle_theme())

        # Notification icon button
        bell_wrap = tk.Frame(right, bg=t["surface"], padx=6, pady=6, cursor="hand2")
        bell_wrap.pack(side="left", padx=(0, 10))
        bell_lbl = tk.Label(bell_wrap, image=self._bell_icon, bg=t["surface"], cursor="hand2")
        bell_lbl.pack(side="left")
        self.notif_dot = tk.Label(
            bell_wrap, text="", font=("Segoe UI", 10, "bold"), fg=t["danger"], bg=t["surface"]
        )
        self.notif_dot.pack(side="left", padx=(3, 0))
        for w in (bell_wrap, bell_lbl, self.notif_dot):
            w.bind("<Button-1>", lambda _e: on_notifications())

        # User avatar + name
        avatar = tk.Label(
            right,
            text="CS",
            font=TYPOGRAPHY["topbar"],
            fg=t["text_on_primary"],
            bg=t["primary"],
            width=3,
            pady=6,
        )
        avatar.pack(side="left", padx=(0, 8))

        tk.Label(
            right,
            text="Cyber Security",
            font=TYPOGRAPHY["topbar"],
            fg=t["text_heading"],
            bg=t["surface"],
        ).pack(side="left")

        # Left: Search (260px, 44px height) + Breadcrumb
        left = tk.Frame(self, bg=t["surface"])
        left.pack(side="left", padx=(20, 8))

        self.search_box = tk.Frame(
            left,
            bg=t["surface_subtle"],
            highlightbackground=t["border"],
            highlightthickness=1,
            width=225,
            height=44,
        )
        self.search_box.pack(side="left")
        self.search_box.pack_propagate(False)

        tk.Label(self.search_box, image=self._search_icon, bg=t["surface_subtle"]).pack(
            side="left", padx=(10, 6)
        )

        self.search_entry = tk.Entry(
            self.search_box,
            textvariable=self.search_var,
            font=TYPOGRAPHY["topbar"],
            fg=t["text_body"],
            bg=t["surface_subtle"],
            bd=0,
            highlightthickness=0,
            insertbackground=t["primary"],
        )
        self.search_entry.pack(side="left", fill="both", expand=True, padx=(0, 8))
        self.search_entry.bind("<FocusIn>", self._focus_in)
        self.search_entry.bind("<FocusOut>", self._focus_out)
        self.search_entry.bind("<Return>", lambda _e: self.on_search())

        # Breadcrumb
        bc = tk.Frame(left, bg=t["surface"])
        bc.pack(side="left", padx=(14, 0))

        tk.Label(
            bc,
            text="Overview / ",
            font=TYPOGRAPHY["topbar"],
            fg=t["text_body"],
            bg=t["surface"],
        ).pack(side="left")

        self.page_label = tk.Label(
            bc,
            text="Dashboard",
            font=TYPOGRAPHY["topbar"],
            fg=t["text_heading"],
            bg=t["surface"],
        )
        self.page_label.pack(side="left")

    def _focus_in(self, _e):
        t = self.tokens
        self.search_box.config(highlightbackground=t["primary"], highlightthickness=2)
        if self.search_var.get() == self.placeholder:
            self.search_var.set("")
            self.search_entry.config(fg=t["text_heading"])

    def _focus_out(self, _e):
        t = self.tokens
        self.search_box.config(highlightbackground=t["border"], highlightthickness=1)
        if not self.search_var.get().strip():
            self.search_var.set(self.placeholder)
            self.search_entry.config(fg=t["text_muted"])

    def set_page_title(self, title):
        self.page_label.config(text=title)
