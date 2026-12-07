"""Tkinter GUI for Password Security Analyzer (Unified Password Security Center)."""

import json
import os
import sys
import tkinter as tk
from tkinter import messagebox, ttk

from dashboard import DashboardPage
from password_analyzer import PasswordAnalyzer
from reuse_checker import ReuseRiskChecker
from theme import LIGHT_TOKENS, SPACING, TYPOGRAPHY, get_tokens
from ui_components import (
    Badge,
    Button,
    Card,
    Sidebar,
    StrengthMeter,
    Topbar,
    make_lucide_icon,
    make_tinted_icon_box,
)


DEFAULT_SETTINGS = {
    "app_name": "Password Security Analyzer",
    "version": "1.0.0",
    "acceptable_length": 8,
    "good_length": 12,
    "mask_passwords_by_default": True,
    "confirm_before_clear": True,
    "dark_mode": False,
}


def get_resource_path(relative_path):
    """Resolve read-only asset paths for both source mode and PyInstaller builds."""
    if getattr(sys, "frozen", False):
        base_dir = getattr(sys, "_MEIPASS", os.path.dirname(sys.executable))
    else:
        base_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_dir, relative_path)


def get_writable_settings_path():
    """Return writable path for data/settings.json next to app or frozen exe."""
    if getattr(sys, "frozen", False):
        base_dir = os.path.dirname(sys.executable)
    else:
        base_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_dir, "data", "settings.json")


def load_settings():
    """Load non-sensitive app preferences from JSON, falling back to defaults."""
    settings = dict(DEFAULT_SETTINGS)
    writable_path = get_writable_settings_path()
    bundled_path = get_resource_path(os.path.join("data", "settings.json"))

    candidate_paths = [writable_path]
    if bundled_path != writable_path:
        candidate_paths.append(bundled_path)

    for path in candidate_paths:
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8") as file:
                    loaded = json.load(file)
                if isinstance(loaded, dict):
                    for key in DEFAULT_SETTINGS:
                        if key in loaded:
                            settings[key] = loaded[key]
                break
            except (OSError, json.JSONDecodeError, ValueError):
                continue

    return settings


def save_settings(settings):
    """Persist only non-sensitive configuration keys to data/settings.json."""
    safe_payload = {key: settings.get(key, val) for key, val in DEFAULT_SETTINGS.items()}
    settings_path = get_writable_settings_path()
    try:
        os.makedirs(os.path.dirname(settings_path), exist_ok=True)
        with open(settings_path, "w", encoding="utf-8") as file:
            json.dump(safe_payload, file, indent=4)
        return True
    except OSError:
        return False


class ScrollableFrame(tk.Frame):
    """Vertically scrollable workspace container."""

    def __init__(self, parent, bg):
        super().__init__(parent, bg=bg)
        self.canvas = tk.Canvas(self, bg=bg, highlightthickness=0, bd=0)
        self.scrollbar = ttk.Scrollbar(
            self, orient="vertical", command=self.canvas.yview, style="Modern.Vertical.TScrollbar"
        )
        self.content = tk.Frame(self.canvas, bg=bg)

        self.window_id = self.canvas.create_window((0, 0), window=self.content, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

        self.content.bind("<Configure>", self._on_content_configure)
        self.canvas.bind("<Configure>", self._on_canvas_configure)

    def _on_content_configure(self, _event):
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def _on_canvas_configure(self, event):
        self.canvas.itemconfigure(self.window_id, width=event.width)

    def scroll_by(self, delta):
        if self.canvas.yview() != (0.0, 1.0):
            self.canvas.yview_scroll(int(-1 * (delta / 120)), "units")


class PasswordSecurityCenterPage(tk.Frame):
    """Unified page combining account entry, validation, strength, reuse check, and history."""

    def __init__(
        self,
        parent,
        analyzer,
        reuse_checker,
        settings,
        on_session_change,
        tokens=LIGHT_TOKENS,
    ):
        super().__init__(parent, bg=tokens["bg"])
        self.analyzer = analyzer
        self.reuse_checker = reuse_checker
        self.settings = settings
        self.on_session_change = on_session_change
        self.tokens = tokens

        self.account_var = tk.StringVar()
        self.password_var = tk.StringVar()
        self.is_masked = bool(settings.get("mask_passwords_by_default", True))
        self.criteria_rows = {}
        self.mini_stat_values = {}

        self._eye_icon = make_lucide_icon("eye", tokens["text_body"], size=17)
        self._eye_off_icon = make_lucide_icon("eye-off", tokens["text_body"], size=17)
        self._check_icon = make_lucide_icon("check", tokens["success"], size=14)
        self._x_icon = make_lucide_icon("x", tokens["danger"], size=14)
        self._warn_icon = make_lucide_icon("alert", tokens["warning"], size=14)
        self._dot_icon = make_lucide_icon("shield", tokens["text_muted"], size=13)

        self._build_ui()
        self.refresh_session_views()

    def _build_ui(self):
        t = self.tokens
        pad = SPACING["page_pad"]

        container = tk.Frame(self, bg=t["bg"])
        container.pack(fill="both", expand=True, padx=pad, pady=pad)

        # Page header
        header = tk.Frame(container, bg=t["bg"])
        header.pack(fill="x", pady=(0, 16))

        title_col = tk.Frame(header, bg=t["bg"])
        title_col.pack(side="left")

        tk.Label(
            title_col,
            text="Password Security Center",
            font=TYPOGRAPHY["page_title"],
            fg=t["text_heading"],
            bg=t["bg"],
            anchor="w",
        ).pack(anchor="w")

        tk.Label(
            title_col,
            text=(
                "Enter an account and password to validate requirements, score strength, "
                "check SHA-256 reuse, and register securely."
            ),
            font=TYPOGRAPHY["body"],
            fg=t["text_body"],
            bg=t["bg"],
            anchor="w",
        ).pack(anchor="w", pady=(4, 0))

        # Compact live session stats strip (4 metrics)
        stats_strip = tk.Frame(container, bg=t["bg"])
        stats_strip.pack(fill="x", pady=(0, 16))
        for col in range(4):
            stats_strip.columnconfigure(col, weight=1, uniform="sc_stat")

        strip_defs = [
            ("total_registered", "REGISTERED ACCOUNTS", "0"),
            ("unique_passwords", "UNIQUE PASSWORDS", "0"),
            ("rejected_reuse_attempts", "REJECTED REUSE", "0"),
            ("security_status", "SECURITY STATUS", "Idle"),
        ]
        for idx, (key, label, init_val) in enumerate(strip_defs):
            padx = (0, 10) if idx < 3 else (0, 0)
            scard = Card(stats_strip, tokens=t, pad=12, hover_lift=False)
            scard.grid(row=0, column=idx, sticky="nsew", padx=padx)

            tk.Label(
                scard.body,
                text=label,
                font=TYPOGRAPHY["label_upper"],
                fg=t["text_label"],
                bg=t["surface"],
                anchor="w",
            ).pack(anchor="w")

            v_font = TYPOGRAPHY["stat_status"] if key == "security_status" else TYPOGRAPHY["stat_number"]
            v_lbl = tk.Label(
                scard.body,
                text=init_val,
                font=v_font,
                fg=t["text_heading"],
                bg=t["surface"],
                anchor="w",
            )
            v_lbl.pack(anchor="w", pady=(4, 0))
            self.mini_stat_values[key] = v_lbl

        # Two-column workspace: Left = Sequential Workflow Card, Right = Accepted Account History
        columns = tk.Frame(container, bg=t["bg"])
        columns.pack(fill="both", expand=True)
        columns.columnconfigure(0, weight=10, uniform="sc_col")
        columns.columnconfigure(1, weight=12, uniform="sc_col")

        # ------------------------------------------------------------------
        # LEFT COLUMN: Unified Account Registration & Validation Workflow
        # ------------------------------------------------------------------
        workflow_card = Card(columns, tokens=t, pad=20, hover_lift=False)
        workflow_card.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        tk.Label(
            workflow_card.body,
            text="Register Account",
            font=TYPOGRAPHY["section_title"],
            fg=t["text_heading"],
            bg=t["surface"],
        ).pack(anchor="w", pady=(0, 14))

        # Step 1: Account Name
        tk.Label(
            workflow_card.body,
            text="1. Account / Service Name",
            font=TYPOGRAPHY["form_label"],
            fg=t["text_label"],
            bg=t["surface"],
        ).pack(anchor="w", pady=(0, 6))

        self.acct_box = tk.Frame(
            workflow_card.body,
            bg=t["surface"],
            highlightbackground=t["border"],
            highlightthickness=1,
            height=44,
        )
        self.acct_box.pack(fill="x", pady=(0, 14))
        self.acct_box.pack_propagate(False)

        self.account_entry = tk.Entry(
            self.acct_box,
            textvariable=self.account_var,
            font=TYPOGRAPHY["body"],
            fg=t["text_heading"],
            bg=t["surface"],
            bd=0,
            highlightthickness=0,
            insertbackground=t["primary"],
        )
        self.account_entry.pack(fill="both", expand=True, padx=12)
        self.account_entry.bind("<Return>", lambda _e: self.password_entry.focus_set())
        self.account_entry.bind(
            "<FocusIn>",
            lambda _e: self.acct_box.config(highlightbackground=t["primary"], highlightthickness=2),
        )
        self.account_entry.bind(
            "<FocusOut>",
            lambda _e: self.acct_box.config(highlightbackground=t["border"], highlightthickness=1),
        )

        # Step 2: Password Entry with Show/Hide Toggle
        tk.Label(
            workflow_card.body,
            text="2. Password",
            font=TYPOGRAPHY["form_label"],
            fg=t["text_label"],
            bg=t["surface"],
        ).pack(anchor="w", pady=(0, 6))

        self.pwd_box = tk.Frame(
            workflow_card.body,
            bg=t["surface"],
            highlightbackground=t["border"],
            highlightthickness=1,
            height=44,
        )
        self.pwd_box.pack(fill="x", pady=(0, 14))
        self.pwd_box.pack_propagate(False)

        self.password_entry = tk.Entry(
            self.pwd_box,
            textvariable=self.password_var,
            show="•" if self.is_masked else "",
            font=TYPOGRAPHY["body"],
            fg=t["text_heading"],
            bg=t["surface"],
            bd=0,
            highlightthickness=0,
            insertbackground=t["primary"],
        )
        self.password_entry.pack(side="left", fill="both", expand=True, padx=(12, 4))
        self.password_entry.bind("<Return>", lambda _e: self.submit_registration())
        self.password_entry.bind(
            "<FocusIn>",
            lambda _e: self.pwd_box.config(highlightbackground=t["primary"], highlightthickness=2),
        )
        self.password_entry.bind(
            "<FocusOut>",
            lambda _e: self.pwd_box.config(highlightbackground=t["border"], highlightthickness=1),
        )

        self.eye_btn = tk.Label(
            self.pwd_box,
            image=self._eye_icon if self.is_masked else self._eye_off_icon,
            bg=t["surface"],
            padx=10,
            cursor="hand2",
        )
        self.eye_btn.pack(side="right", fill="y")
        self.eye_btn.bind("<Button-1>", lambda _e: self.toggle_visibility())

        # Action Buttons (auto-sized with 18-20px horizontal padding, 42px height, zero clipping)
        btn_row_1 = tk.Frame(workflow_card.body, bg=t["surface"])
        btn_row_1.pack(fill="x", pady=(0, 8))

        Button(
            btn_row_1,
            text="Validate & Register",
            command=self.submit_registration,
            tokens=t,
            variant="primary",
            bg_parent=t["surface"],
            width=None,
            height=42,
            pad_x=18,
            font=TYPOGRAPHY["button"],
        ).pack(side="left", padx=(0, 10))

        Button(
            btn_row_1,
            text="Check Strength",
            command=self.preview_strength,
            tokens=t,
            variant="outline",
            bg_parent=t["surface"],
            width=None,
            height=42,
            pad_x=18,
            font=TYPOGRAPHY["button"],
        ).pack(side="left")

        btn_row_2 = tk.Frame(workflow_card.body, bg=t["surface"])
        btn_row_2.pack(fill="x", pady=(0, 14))

        Button(
            btn_row_2,
            text="Clear",
            command=self.clear_inputs,
            tokens=t,
            variant="ghost",
            bg_parent=t["surface"],
            width=None,
            height=42,
            pad_x=20,
            font=TYPOGRAPHY["button"],
        ).pack(side="left")

        # Reuse Detection & Registration Result Banner
        self.result_banner = tk.Frame(
            workflow_card.body,
            bg=t["surface_subtle"],
            highlightbackground=t["border"],
            highlightthickness=1,
            padx=14,
            pady=12,
        )
        self.result_banner.pack(fill="x", pady=(0, 14))

        self.result_title = tk.Label(
            self.result_banner,
            text="READY FOR VALIDATION",
            font=TYPOGRAPHY["label_upper"],
            fg=t["text_label"],
            bg=t["surface_subtle"],
            anchor="w",
        )
        self.result_title.pack(anchor="w")

        self.result_message = tk.Label(
            self.result_banner,
            text="Enter an account name and password, then click Validate & Register.",
            font=TYPOGRAPHY["body"],
            fg=t["text_body"],
            bg=t["surface_subtle"],
            wraplength=340,
            justify="left",
            anchor="w",
        )
        self.result_message.pack(anchor="w", pady=(4, 0))

        # Step 3 & 4: Strength Score & Animated Progress Bar
        meter_head = tk.Frame(workflow_card.body, bg=t["surface"])
        meter_head.pack(fill="x", pady=(0, 6))

        self.strength_badge = Badge(meter_head, "NOT EVALUATED", tokens=t, tone="neutral")
        self.strength_badge.pack(side="left")

        self.score_label = tk.Label(
            meter_head,
            text="Score: 0 / 100  ·  0 chars",
            font=TYPOGRAPHY["body_medium"],
            fg=t["text_heading"],
            bg=t["surface"],
        )
        self.score_label.pack(side="right")

        self.strength_meter = StrengthMeter(workflow_card.body, tokens=t, height=9)
        self.strength_meter.pack(fill="x", pady=(0, 14))

        # Requirements Checklist
        tk.Label(
            workflow_card.body,
            text="Password Requirements",
            font=TYPOGRAPHY["form_label"],
            fg=t["text_label"],
            bg=t["surface"],
        ).pack(anchor="w", pady=(0, 8))

        criteria_items = [
            ("length", "Minimum 8 chars (12+ recommended)"),
            ("uppercase", "Uppercase letter (A-Z)"),
            ("lowercase", "Lowercase letter (a-z)"),
            ("numbers", "Numeric digit (0-9)"),
            ("special", "Special character (!@#$...)"),
            ("patterns", "No common, repeated, or sequential patterns"),
        ]

        for key, label_text in criteria_items:
            row = tk.Frame(workflow_card.body, bg=t["surface"])
            row.pack(fill="x", pady=3)

            ic_lbl = tk.Label(row, image=self._dot_icon, bg=t["surface"])
            ic_lbl.pack(side="left", padx=(0, 8))

            desc_lbl = tk.Label(
                row,
                text=label_text,
                font=TYPOGRAPHY["body"],
                fg=t["text_body"],
                bg=t["surface"],
                anchor="w",
            )
            desc_lbl.pack(side="left", fill="x", expand=True)

            status_lbl = tk.Label(
                row,
                text="Pending",
                font=TYPOGRAPHY["caption_bold"],
                fg=t["text_body"],
                bg=t["surface"],
            )
            status_lbl.pack(side="right")

            self.criteria_rows[key] = (ic_lbl, desc_lbl, status_lbl)

        tk.Frame(workflow_card.body, bg=t["border"], height=1).pack(fill="x", pady=(12, 10))

        tk.Label(
            workflow_card.body,
            text="Suggestions",
            font=TYPOGRAPHY["form_label"],
            fg=t["text_label"],
            bg=t["surface"],
        ).pack(anchor="w", pady=(0, 6))

        self.suggestions_label = tk.Label(
            workflow_card.body,
            text="Weak passwords cannot be registered. Medium or Strong unique passwords are accepted.",
            font=TYPOGRAPHY["body"],
            fg=t["text_body"],
            bg=t["surface"],
            wraplength=390,
            justify="left",
            anchor="w",
        )
        self.suggestions_label.pack(anchor="w")

        # ------------------------------------------------------------------
        # RIGHT COLUMN: Accepted Account History Table
        # ------------------------------------------------------------------
        history_card = Card(columns, tokens=t, pad=20, hover_lift=False)
        history_card.grid(row=0, column=1, sticky="nsew", padx=(10, 0))

        hist_head = tk.Frame(history_card.body, bg=t["surface"])
        hist_head.pack(fill="x", pady=(0, 12))

        htitles = tk.Frame(hist_head, bg=t["surface"])
        htitles.pack(side="left", fill="x", expand=True)

        tk.Label(
            htitles,
            text="Accepted Account History",
            font=TYPOGRAPHY["section_title"],
            fg=t["text_heading"],
            bg=t["surface"],
        ).pack(anchor="w")

        tk.Label(
            htitles,
            text="Only validated, unique accounts appear here. Passwords & hashes are hidden.",
            font=TYPOGRAPHY["body"],
            fg=t["text_body"],
            bg=t["surface"],
            wraplength=340,
            justify="left",
        ).pack(anchor="w", pady=(2, 0))

        self.history_count_badge = Badge(hist_head, "0 Accepted", tokens=t, tone="neutral")
        self.history_count_badge.pack(side="right", anchor="n", pady=(2, 0))

        hist_actions = tk.Frame(history_card.body, bg=t["surface"])
        hist_actions.pack(fill="x", pady=(0, 12))

        Button(
            hist_actions,
            text="Remove Selected",
            command=self.remove_selected_account,
            tokens=t,
            variant="outline",
            bg_parent=t["surface"],
            width=None,
            height=42,
            pad_x=18,
            font=TYPOGRAPHY["button"],
        ).pack(side="left", padx=(0, 10))

        Button(
            hist_actions,
            text="Clear Session",
            command=self.clear_session_accounts,
            tokens=t,
            variant="danger",
            bg_parent=t["surface"],
            width=None,
            height=42,
            pad_x=18,
            font=TYPOGRAPHY["button"],
        ).pack(side="left")

        tree_wrap = tk.Frame(
            history_card.body,
            bg=t["border"],
            highlightbackground=t["border"],
            highlightthickness=1,
        )
        tree_wrap.pack(fill="both", expand=True, pady=(0, 12))

        self.tree = ttk.Treeview(
            tree_wrap,
            columns=("account", "strength", "status", "action"),
            show="headings",
            height=11,
            style="Modern.Treeview",
            selectmode="browse",
        )
        self.tree.heading("account", text="Account")
        self.tree.heading("strength", text="Strength")
        self.tree.heading("status", text="Security Status")
        self.tree.heading("action", text="Action")

        self.tree.column("account", width=96, minwidth=80, anchor="w", stretch=True)
        self.tree.column("strength", width=148, minwidth=120, anchor="w", stretch=True)
        self.tree.column("status", width=148, minwidth=120, anchor="w", stretch=True)
        self.tree.column("action", width=74, minwidth=64, anchor="center", stretch=False)

        self.tree.tag_configure("strong_even", foreground=t["text_table"], background=t["surface"])
        self.tree.tag_configure("strong_odd", foreground=t["text_table"], background=t["surface_subtle"])
        self.tree.tag_configure("medium_even", foreground=t["text_table"], background=t["surface"])
        self.tree.tag_configure("medium_odd", foreground=t["text_table"], background=t["surface_subtle"])

        self.tree.bind("<Double-1>", lambda _e: self.remove_selected_account())

        t_scroll = ttk.Scrollbar(
            tree_wrap, orient="vertical", command=self.tree.yview, style="Modern.Vertical.TScrollbar"
        )
        self.tree.configure(yscrollcommand=t_scroll.set)
        self.tree.pack(side="left", fill="both", expand=True)
        t_scroll.pack(side="right", fill="y")

        tk.Label(
            history_card.body,
            text="Tip: Select any row and click 'Remove Selected' (or double-click) to remove an account and its SHA-256 hash.",
            font=TYPOGRAPHY["caption"],
            fg=t["text_body"],
            bg=t["surface"],
            wraplength=420,
            justify="left",
            anchor="w",
        ).pack(anchor="w")

    def apply_mask_preference(self, mask_by_default):
        self.is_masked = bool(mask_by_default)
        self.password_entry.config(show="•" if self.is_masked else "")
        self.eye_btn.config(image=self._eye_icon if self.is_masked else self._eye_off_icon)

    def toggle_visibility(self):
        self.is_masked = not self.is_masked
        self.password_entry.config(show="•" if self.is_masked else "")
        self.eye_btn.config(image=self._eye_icon if self.is_masked else self._eye_off_icon)

    def _set_banner(self, title, message, tone="neutral"):
        t = self.tokens
        styles = {
            "neutral": (t["text_label"], t["text_body"], t["surface_subtle"], t["border"]),
            "success": (t["success"], t["text_heading"], t["success_bg"], t["success"]),
            "warning": (t["warning"], t["text_heading"], t["warning_bg"], t["warning"]),
            "danger": (t["danger"], t["text_heading"], t["danger_bg"], t["danger"]),
        }
        title_fg, msg_fg, bg, border = styles.get(tone, styles["neutral"])
        self.result_banner.config(bg=bg, highlightbackground=border)
        self.result_title.config(text=title, fg=title_fg, bg=bg)
        self.result_message.config(text=message, fg=msg_fg, bg=bg)

    def _update_criterion(self, key, state, status_text):
        t = self.tokens
        ic_lbl, desc_lbl, status_lbl = self.criteria_rows[key]
        if state == "pass":
            ic_lbl.config(image=self._check_icon)
            desc_lbl.config(fg=t["text_heading"])
            status_lbl.config(text=status_text, fg=t["success"])
        elif state == "warn":
            ic_lbl.config(image=self._warn_icon)
            desc_lbl.config(fg=t["text_heading"])
            status_lbl.config(text=status_text, fg=t["warning"])
        elif state == "fail":
            ic_lbl.config(image=self._x_icon)
            desc_lbl.config(fg=t["text_body"])
            status_lbl.config(text=status_text, fg=t["danger"])
        else:
            ic_lbl.config(image=self._dot_icon)
            desc_lbl.config(fg=t["text_body"])
            status_lbl.config(text=status_text, fg=t["text_muted"])

    def _render_analysis(self, analysis):
        t = self.tokens
        if not analysis or not analysis.get("valid"):
            self.strength_badge.set_badge("NOT EVALUATED", "neutral")
            self.score_label.config(text="Score: 0 / 100  ·  0 chars", fg=t["text_muted"])
            self.strength_meter.set_score(0)
            for key in self.criteria_rows:
                self._update_criterion(key, "reset", "Pending")
            self.suggestions_label.config(
                text="Enter a password to evaluate requirements and view suggestions.",
                fg=t["text_body"],
            )
            return

        strength = analysis["strength"]
        score = analysis["score"]
        length = analysis["length"]
        length_status = analysis["length_status"]

        tone = {"Weak": "danger", "Medium": "warning", "Strong": "success"}.get(strength, "neutral")
        self.strength_badge.set_badge(strength.upper(), tone)
        self.score_label.config(
            text=f"Score: {score} / 100  ·  {length} chars ({length_status})",
            fg=t["text_body"],
        )
        self.strength_meter.set_score(score)

        if length_status == "Good":
            self._update_criterion("length", "pass", f"Good ({length})")
        elif length_status == "Acceptable":
            self._update_criterion("length", "warn", f"Acceptable ({length})")
        else:
            self._update_criterion("length", "fail", f"Weak ({length})")

        for key in ("uppercase", "lowercase", "numbers", "special"):
            passed = analysis["criteria"][key]
            self._update_criterion(key, "pass" if passed else "fail", "Pass" if passed else "Missing")

        self._update_criterion(
            "patterns",
            "pass" if analysis["pattern_ok"] else "fail",
            "Pass" if analysis["pattern_ok"] else "Risk",
        )

        lines = [f"• {issue}" for issue in analysis["pattern_issues"]]
        lines.extend(f"• {s}" for s in analysis["suggestions"])
        self.suggestions_label.config(text="\n".join(lines), fg=t["text_heading"])

    def preview_strength(self):
        """Evaluate password strength & checklist without registering yet."""
        try:
            analysis = self.analyzer.analyze_password(self.password_var.get())
            self._render_analysis(analysis)
            if not analysis["valid"]:
                self._set_banner("INVALID PASSWORD", analysis["error"], "danger")
                return analysis

            if analysis["strength"] == "Weak":
                self._set_banner(
                    "WEAK PASSWORD — NOT READY",
                    "Improve this password before registering; weak passwords will be rejected.",
                    "warning",
                )
            else:
                self._set_banner(
                    f"STRENGTH CHECK PASSED ({analysis['strength'].upper()})",
                    "Password meets strength requirements. Click 'Validate & Register' to run reuse check.",
                    "success",
                )
            self.on_session_change(analysis)
            return analysis
        except Exception:
            self._set_banner(
                "VALIDATION ERROR",
                "An unexpected error occurred while checking password strength.",
                "danger",
            )
            return None

    def submit_registration(self):
        """Execute the full sequential 6-step validation, strength, reuse, and registration flow."""
        try:
            outcome = self.reuse_checker.register_account(
                self.account_var.get(),
                self.password_var.get(),
                self.analyzer,
            )
        except Exception:
            self.password_var.set("")
            self._set_banner(
                "UNEXPECTED ERROR",
                "Unable to complete registration due to an unexpected error.",
                "danger",
            )
            return None

        analysis = outcome.get("analysis")
        if analysis is not None:
            self._render_analysis(analysis)

        stage = outcome["stage"]
        if stage == "account":
            self._set_banner(outcome["status"], outcome["message"], "danger")
        elif stage == "password":
            self._set_banner(outcome["status"], outcome["message"], "danger")
        elif stage == "strength":
            self._set_banner(outcome["status"], outcome["message"], "warning")
            self.on_session_change(analysis)
        elif stage == "reuse":
            # Reject submission, do NOT add account or save hash, clear password input
            self.password_var.set("")
            self._set_banner(outcome["status"], outcome["message"], "danger")
            self.password_entry.focus_set()
            self.refresh_session_views(analysis)
        elif stage == "accepted":
            # Accepted: clear inputs and refresh stats + history immediately
            self.account_var.set("")
            self.password_var.set("")
            self._set_banner(outcome["status"], outcome["message"], "success")
            self.account_entry.focus_set()
            self.refresh_session_views(analysis)

        return outcome

    def clear_inputs(self):
        """Clear account and password fields and reset validation display."""
        self.account_var.set("")
        self.password_var.set("")
        self._render_analysis(None)
        self._set_banner(
            "READY FOR VALIDATION",
            "Enter an account name and password, then click Validate & Register.",
            "neutral",
        )

    def remove_selected_account(self):
        """Remove selected accepted account and its SHA-256 hash from memory."""
        selected = self.tree.selection()
        if not selected:
            self._set_banner(
                "NO ACCOUNT SELECTED",
                "Select an account row in the history table first to remove it.",
                "warning",
            )
            return
        vals = self.tree.item(selected[0], "values")
        if vals and self.reuse_checker.remove_account(str(vals[0])):
            self._set_banner(
                "ACCOUNT REMOVED",
                f"Removed '{vals[0]}' and its SHA-256 hash from session memory.",
                "neutral",
            )
            self.refresh_session_views()

    def clear_session_accounts(self):
        """Clear all registered session accounts and hashes after optional confirmation."""
        has_accounts = len(self.reuse_checker.get_account_names()) > 0
        if has_accounts and self.settings.get("confirm_before_clear", True):
            if not messagebox.askyesno(
                "Clear Session Accounts",
                "Clear all registered accounts and hashes from session memory?",
            ):
                return
        self.reuse_checker.clear_all()
        self.clear_inputs()
        self._set_banner(
            "SESSION CLEARED",
            "All registered accounts and SHA-256 hashes were cleared from memory.",
            "neutral",
        )
        self.refresh_session_views()

    def select_account_by_name(self, query):
        """Highlight the first accepted account matching `query`."""
        q = query.strip().lower()
        if not q:
            return False
        for iid in self.tree.get_children():
            vals = self.tree.item(iid, "values")
            if vals and q in str(vals[0]).lower():
                self.tree.selection_set(iid)
                self.tree.see(iid)
                return True
        return False

    def refresh_session_views(self, latest_analysis=None):
        """Sync accepted account history table, compact stats strip, and Dashboard."""
        t = self.tokens
        summary = self.reuse_checker.get_session_summary()

        for iid in self.tree.get_children():
            self.tree.delete(iid)

        for idx, row in enumerate(summary["accounts"]):
            parity = "even" if idx % 2 == 0 else "odd"
            prefix = "strong" if row["strength"] == "Strong" else "medium"
            self.tree.insert(
                "",
                "end",
                values=(
                    row["account"],
                    row["strength_display"],
                    row["security_status"],
                    "Remove",
                ),
                tags=(f"{prefix}_{parity}",),
            )

        self.mini_stat_values["total_registered"].config(text=str(summary["total_registered"]))
        self.mini_stat_values["unique_passwords"].config(text=str(summary["unique_passwords"]))
        self.mini_stat_values["rejected_reuse_attempts"].config(
            text=str(summary["rejected_reuse_attempts"]),
            fg=t["danger"] if summary["rejected_reuse_attempts"] > 0 else t["text_heading"],
        )

        status = summary["security_status"]
        status_fg = {
            "Idle": t["text_heading"],
            "Protected": t["success"],
            "Reuse Blocked": t["warning"],
        }.get(status, t["text_heading"])
        self.mini_stat_values["security_status"].config(text=status, fg=status_fg)

        self.history_count_badge.set_badge(
            f"{summary['total_registered']} Accepted",
            "success" if summary["total_registered"] > 0 else "neutral",
        )

        self.on_session_change(latest_analysis)
        return summary


class SecurityTipsPage(tk.Frame):
    """Clean 2-column grid of tip cards with Lucide icons, title, and 2-line advice."""

    TIPS = [
        ("key", "Use 12 or More Characters", "Length is your strongest defense against brute-force attacks. Aim for 12+ characters or a passphrase."),
        ("shield-check", "Mix Character Types", "Combine uppercase, lowercase, digits, and symbols naturally rather than appending '1!' at the end."),
        ("layers", "Never Reuse Passwords", "Breached credentials are automatically tested on other sites. Give every service a unique password."),
        ("lock", "Protect Critical Accounts First", "Email, banking, and developer accounts should always use your strongest, unique passwords."),
        ("alert", "Avoid Predictable Patterns", "Skip birthdays, names, keyboard walks ('qwerty'), and common sequences ('123456')."),
        ("lightbulb", "Enable 2FA & Password Managers", "Turn on Two-Factor Authentication everywhere and store unique passwords in a reputable manager."),
    ]

    def __init__(self, parent, tokens=LIGHT_TOKENS):
        super().__init__(parent, bg=tokens["bg"])
        self.tokens = tokens
        self._icons = []
        self._build_ui()

    def _build_ui(self):
        t = self.tokens
        pad = SPACING["page_pad"]

        container = tk.Frame(self, bg=t["bg"])
        container.pack(fill="both", expand=True, padx=pad, pady=pad)

        tk.Label(
            container,
            text="Security Tips",
            font=TYPOGRAPHY["page_title"],
            fg=t["text_heading"],
            bg=t["bg"],
            anchor="w",
        ).pack(anchor="w")

        tk.Label(
            container,
            text="Practical security hygiene for stronger, safer accounts.",
            font=TYPOGRAPHY["body"],
            fg=t["text_body"],
            bg=t["bg"],
            anchor="w",
        ).pack(anchor="w", pady=(4, 18))

        grid = tk.Frame(container, bg=t["bg"])
        grid.pack(fill="both", expand=True)
        grid.columnconfigure(0, weight=1, uniform="tip")
        grid.columnconfigure(1, weight=1, uniform="tip")

        for idx, (icon_name, title, desc) in enumerate(self.TIPS):
            r, c = idx // 2, idx % 2
            padx = (0, 10) if c == 0 else (10, 0)
            card = Card(grid, tokens=t, pad=20, hover_lift=True)
            card.grid(row=r, column=c, sticky="nsew", padx=padx, pady=(0, 16))

            ic = make_tinted_icon_box(
                icon_name, t["primary_tint"], t["primary"], size=36, radius=9, icon_size=18
            )
            self._icons.append(ic)

            head = tk.Frame(card.body, bg=t["surface"])
            head.pack(fill="x", pady=(0, 8))
            tk.Label(head, image=ic, bg=t["surface"]).pack(side="left", padx=(0, 12))
            tk.Label(
                head,
                text=title,
                font=TYPOGRAPHY["card_title"],
                fg=t["text_heading"],
                bg=t["surface"],
                anchor="w",
            ).pack(side="left")

            tk.Label(
                card.body,
                text=desc,
                font=TYPOGRAPHY["body"],
                fg=t["text_body"],
                bg=t["surface"],
                wraplength=390,
                justify="left",
                anchor="w",
            ).pack(anchor="w")


class AboutPage(tk.Frame):
    """Single centered card with app info, offline privacy statement, and preferences."""

    def __init__(self, parent, settings, on_settings_saved, tokens=LIGHT_TOKENS):
        super().__init__(parent, bg=tokens["bg"])
        self.settings = settings
        self.on_settings_saved = on_settings_saved
        self.tokens = tokens

        self.mask_var = tk.BooleanVar(value=bool(settings.get("mask_passwords_by_default", True)))
        self.confirm_clear_var = tk.BooleanVar(
            value=bool(settings.get("confirm_before_clear", True))
        )
        self._logo = make_tinted_icon_box(
            "shield", tokens["primary"], tokens["text_on_primary"], size=44, radius=10, icon_size=22
        )
        self._build_ui()

    def _build_ui(self):
        t = self.tokens
        pad = SPACING["page_pad"]

        outer = tk.Frame(self, bg=t["bg"])
        outer.pack(fill="both", expand=True, padx=pad, pady=pad)

        col = tk.Frame(outer, bg=t["bg"], width=640)
        col.pack(anchor="n")

        card = Card(col, tokens=t, pad=24, hover_lift=False)
        card.pack(fill="x")

        head = tk.Frame(card.body, bg=t["surface"])
        head.pack(fill="x", pady=(0, 16))
        tk.Label(head, image=self._logo, bg=t["surface"]).pack(side="left", padx=(0, 14))

        titles = tk.Frame(head, bg=t["surface"])
        titles.pack(side="left")
        tk.Label(
            titles,
            text="Password Security Analyzer",
            font=TYPOGRAPHY["page_title"],
            fg=t["text_heading"],
            bg=t["surface"],
        ).pack(anchor="w")
        tk.Label(
            titles,
            text=f"Version {self.settings.get('version', '1.0.0')}  ·  Programming Fundamentals Project",
            font=TYPOGRAPHY["body"],
            fg=t["text_body"],
            bg=t["surface"],
        ).pack(anchor="w")

        sections = [
            (
                "Privacy Statement",
                "This application runs 100% offline. No passwords are ever saved to disk, "
                "transmitted over a network, or logged. All checks stay strictly in session memory "
                "and are cleared immediately when you clear or close the application.",
            ),
            (
                "Unified Security Workflow",
                "Password Security Center validates password requirements, computes a 0-100 "
                "strength score, rejects weak passwords, and blocks password reuse using "
                "in-memory SHA-256 comparison before registering any account.",
            ),
        ]

        for label, body_text in sections:
            tk.Label(
                card.body,
                text=label,
                font=TYPOGRAPHY["form_label"],
                fg=t["text_label"],
                bg=t["surface"],
            ).pack(anchor="w", pady=(8, 4))
            tk.Label(
                card.body,
                text=body_text,
                font=TYPOGRAPHY["body"],
                fg=t["text_body"],
                bg=t["surface"],
                wraplength=560,
                justify="left",
                anchor="w",
            ).pack(anchor="w", pady=(0, 10))

        tk.Frame(card.body, bg=t["border"], height=1).pack(fill="x", pady=(6, 14))

        tk.Label(
            card.body,
            text="Preferences (data/settings.json)",
            font=TYPOGRAPHY["form_label"],
            fg=t["text_label"],
            bg=t["surface"],
        ).pack(anchor="w", pady=(0, 8))

        tk.Checkbutton(
            card.body,
            text="Mask password inputs by default",
            variable=self.mask_var,
            font=TYPOGRAPHY["body"],
            fg=t["text_heading"],
            bg=t["surface"],
            selectcolor=t["surface_subtle"],
            activebackground=t["surface"],
            activeforeground=t["text_heading"],
        ).pack(anchor="w", pady=2)

        tk.Checkbutton(
            card.body,
            text="Confirm before clearing session accounts",
            variable=self.confirm_clear_var,
            font=TYPOGRAPHY["body"],
            fg=t["text_heading"],
            bg=t["surface"],
            selectcolor=t["surface_subtle"],
            activebackground=t["surface"],
            activeforeground=t["text_heading"],
        ).pack(anchor="w", pady=2)

        row = tk.Frame(card.body, bg=t["surface"])
        row.pack(fill="x", pady=(14, 0))

        Button(
            row,
            text="Save Preferences",
            command=self._save_preferences,
            tokens=t,
            variant="primary",
            bg_parent=t["surface"],
            width=None,
            height=42,
            pad_x=20,
            font=TYPOGRAPHY["button"],
        ).pack(side="left")

        self.pref_status_label = tk.Label(
            row, text="", font=TYPOGRAPHY["caption"], fg=t["success"], bg=t["surface"]
        )
        self.pref_status_label.pack(side="left", padx=(12, 0))

    def _save_preferences(self):
        t = self.tokens
        self.settings["mask_passwords_by_default"] = bool(self.mask_var.get())
        self.settings["confirm_before_clear"] = bool(self.confirm_clear_var.get())
        saved = save_settings(self.settings)
        self.on_settings_saved(self.settings)
        self.pref_status_label.config(
            text="Preferences saved." if saved else "Applied for current session.",
            fg=t["success"] if saved else t["warning"],
        )


class PasswordSecurityApp:
    """Main Tkinter controller managing responsive shell, theme mode, pages, and session state."""

    PAGE_TITLES = {
        "dashboard": "Dashboard",
        "security_center": "Security Center",
        "tips": "Security Tips",
        "about": "About",
    }

    def __init__(self, root):
        self.root = root
        self.settings = load_settings()
        self.dark_mode = bool(self.settings.get("dark_mode", False))
        self.tokens = get_tokens(self.dark_mode)

        self.analyzer = PasswordAnalyzer(
            acceptable_length=int(self.settings.get("acceptable_length", 8)),
            good_length=int(self.settings.get("good_length", 12)),
        )
        self.reuse_checker = ReuseRiskChecker()
        self.strength_history = []
        self.current_page_name = "dashboard"
        self._notif_popup = None

        self.pages = {}
        self.scroll_wrappers = {}
        self._search_placeholder = "Search accounts..."
        self.search_var = tk.StringVar(value=self._search_placeholder)
        self.shell_frame = None

        self._configure_window()
        self._build_shell()
        self.root.bind("<Configure>", self._on_window_resize)
        self.root.bind_all("<MouseWheel>", self._on_mousewheel)

    def _configure_window(self):
        self.root.title("Password Security Analyzer")
        self.root.geometry("1360x860")
        self.root.minsize(1000, 680)
        self.root.configure(bg=self.tokens["bg"])
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

        ico_path = get_resource_path(os.path.join("assets", "icons", "app_icon.ico"))
        if os.path.exists(ico_path):
            try:
                self.root.iconbitmap(ico_path)
            except tk.TclError:
                pass

    def _configure_ttk_styles(self):
        t = self.tokens
        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure(
            "Modern.Treeview",
            background=t["surface"],
            foreground=t["text_table"],
            fieldbackground=t["surface"],
            bordercolor=t["border"],
            rowheight=40,
            font=TYPOGRAPHY["table"],
        )
        style.map(
            "Modern.Treeview",
            background=[("selected", t["primary_tint"])],
            foreground=[("selected", t["text_heading"])],
        )
        style.configure(
            "Modern.Treeview.Heading",
            background=t["surface_subtle"],
            foreground=t["text_heading"],
            bordercolor=t["border"],
            relief="flat",
            font=TYPOGRAPHY["table_heading"],
            padding=(10, 10),
        )
        style.map("Modern.Treeview.Heading", background=[("active", t["surface_hover"])])
        style.configure(
            "Modern.Vertical.TScrollbar",
            background=t["border_strong"],
            troughcolor=t["bg"],
            bordercolor=t["bg"],
            arrowcolor=t["text_muted"],
            relief="flat",
        )

    def _build_shell(self):
        """Construct (or rebuild on theme toggle) the full app shell while preserving session data."""
        t = self.tokens
        self.root.configure(bg=t["bg"])
        self._configure_ttk_styles()

        if self.shell_frame is not None:
            self.shell_frame.destroy()
        self.pages.clear()
        self.scroll_wrappers.clear()

        self.shell_frame = tk.Frame(self.root, bg=t["bg"])
        self.shell_frame.pack(fill="both", expand=True)

        self.sidebar = Sidebar(self.shell_frame, t, self.show_page)
        self.sidebar.pack(side="left", fill="y")
        tk.Frame(self.shell_frame, bg=t["border"], width=1).pack(side="left", fill="y")

        right_shell = tk.Frame(self.shell_frame, bg=t["bg"])
        right_shell.pack(side="right", fill="both", expand=True)

        self.topbar = Topbar(
            right_shell,
            t,
            self.search_var,
            self._run_search,
            self._toggle_notifications,
            self.toggle_dark_mode,
        )
        self.topbar.pack(side="top", fill="x")
        tk.Frame(right_shell, bg=t["border"], height=1).pack(side="top", fill="x")

        self.main_area = tk.Frame(right_shell, bg=t["bg"])
        self.main_area.pack(fill="both", expand=True)

        self._register_page("dashboard", lambda p: DashboardPage(p, self.show_page, t))
        self._register_page(
            "security_center",
            lambda p: PasswordSecurityCenterPage(
                p, self.analyzer, self.reuse_checker, self.settings, self.handle_session_update, t
            ),
        )
        self._register_page("tips", lambda p: SecurityTipsPage(p, t))
        self._register_page(
            "about",
            lambda p: AboutPage(p, self.settings, self.handle_settings_saved, t),
        )

        self.show_page(self.current_page_name or "dashboard")
        self.update_dashboard()

    def toggle_dark_mode(self):
        self.dark_mode = not self.dark_mode
        self.settings["dark_mode"] = self.dark_mode
        save_settings(self.settings)
        self.tokens = get_tokens(self.dark_mode)
        Card._image_cache.clear()
        self._build_shell()

    def _on_window_resize(self, event):
        if event.widget is not self.root:
            return
        if hasattr(self, "sidebar"):
            self.sidebar.set_collapsed(event.width < SPACING["collapse_breakpoint"])

    def _register_page(self, name, builder_fn):
        wrapper = ScrollableFrame(self.main_area, bg=self.tokens["bg"])
        wrapper.place(relx=0, rely=0, relwidth=1, relheight=1)
        page = builder_fn(wrapper.content)
        page.pack(fill="both", expand=True)
        self.scroll_wrappers[name] = wrapper
        self.pages[name] = page

    def _on_mousewheel(self, event):
        if not self.current_page_name:
            return
        if isinstance(event.widget, ttk.Treeview):
            return
        wrapper = self.scroll_wrappers.get(self.current_page_name)
        if wrapper:
            wrapper.scroll_by(event.delta)

    def show_page(self, page_name):
        if page_name not in self.scroll_wrappers:
            return
        self.current_page_name = page_name
        wrapper = self.scroll_wrappers[page_name]
        wrapper.tkraise()
        wrapper.canvas.yview_moveto(0)
        self.sidebar.set_active(page_name)
        self.topbar.set_page_title(self.PAGE_TITLES.get(page_name, page_name.title()))

    def _run_search(self):
        raw = self.search_var.get().strip()
        if not raw or raw == self._search_placeholder:
            return
        q = raw.lower()
        if any(w in q for w in ("dash", "home", "overview", "stat")):
            self.show_page("dashboard")
        elif any(w in q for w in ("center", "analy", "strength", "reuse", "register", "pass")):
            self.show_page("security_center")
        elif any(w in q for w in ("tip", "2fa", "mfa", "advice")):
            self.show_page("tips")
        elif any(w in q for w in ("about", "pref", "setting", "info")):
            self.show_page("about")
        else:
            self.show_page("security_center")
            self.pages["security_center"].select_account_by_name(q)

    def _toggle_notifications(self):
        t = self.tokens
        if self._notif_popup and self._notif_popup.winfo_exists():
            self._notif_popup.destroy()
            self._notif_popup = None
            return

        summary = self.reuse_checker.get_session_summary()
        popup = tk.Toplevel(self.root)
        popup.title("Security Alerts")
        popup.configure(bg=t["surface"])
        popup.resizable(False, False)
        popup.transient(self.root)

        rx = self.root.winfo_rootx() + self.root.winfo_width() - 360
        ry = self.root.winfo_rooty() + 72
        popup.geometry(f"330x200+{max(rx, 40)}+{max(ry, 40)}")

        box = tk.Frame(
            popup,
            bg=t["surface"],
            highlightbackground=t["border"],
            highlightthickness=1,
            padx=16,
            pady=14,
        )
        box.pack(fill="both", expand=True)

        tk.Label(
            box,
            text="Session Alerts",
            font=TYPOGRAPHY["card_title"],
            fg=t["text_heading"],
            bg=t["surface"],
        ).pack(anchor="w", pady=(0, 8))

        if summary["total_registered"] == 0 and summary["rejected_reuse_attempts"] == 0:
            msg = "No accounts registered yet. Open Password Security Center to begin."
            fg = t["text_muted"]
        elif summary["rejected_reuse_attempts"] == 0:
            msg = f"Protected: {summary['total_registered']} registered account(s) with unique passwords."
            fg = t["success"]
        else:
            msg = (
                f"Blocked {summary['rejected_reuse_attempts']} password reuse attempt(s).\n"
                f"{summary['total_registered']} account(s) currently registered securely."
            )
            fg = t["warning"]

        tk.Label(
            box,
            text=msg,
            font=TYPOGRAPHY["body"],
            fg=fg,
            bg=t["surface"],
            wraplength=290,
            justify="left",
            anchor="nw",
        ).pack(fill="both", expand=True, anchor="nw")

        Button(
            box,
            text="Close",
            command=popup.destroy,
            tokens=t,
            variant="outline",
            bg_parent=t["surface"],
            width=None,
            height=40,
            pad_x=18,
            font=TYPOGRAPHY["button"],
        ).pack(anchor="e", pady=(8, 0))

        self._notif_popup = popup

    def handle_session_update(self, analysis_result=None):
        if analysis_result and analysis_result.get("valid"):
            self.strength_history.append(
                {
                    "strength": analysis_result["strength"],
                    "score": analysis_result["score"],
                    "criteria": dict(analysis_result["criteria"]),
                }
            )
        self.update_dashboard()

    def handle_settings_saved(self, new_settings):
        self.settings = new_settings
        mask = bool(new_settings.get("mask_passwords_by_default", True))
        if "security_center" in self.pages:
            self.pages["security_center"].settings = new_settings
            self.pages["security_center"].apply_mask_preference(mask)

    def update_dashboard(self):
        if "dashboard" not in self.pages:
            return
        summary = self.reuse_checker.get_session_summary()
        self.pages["dashboard"].update_stats(summary, self.strength_history)
        if summary["rejected_reuse_attempts"] > 0:
            self.topbar.notif_dot.config(
                text=str(summary["rejected_reuse_attempts"]), fg=self.tokens["warning"]
            )
        else:
            self.topbar.notif_dot.config(text="")

    def on_close(self):
        self.reuse_checker.clear_all()
        self.strength_history.clear()
        if self._notif_popup and self._notif_popup.winfo_exists():
            self._notif_popup.destroy()
        if "security_center" in self.pages:
            self.pages["security_center"].account_var.set("")
            self.pages["security_center"].password_var.set("")
        self.root.destroy()
