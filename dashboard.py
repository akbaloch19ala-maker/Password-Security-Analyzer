"""Dashboard page for Password Security Analyzer (Unified Security Workflow)."""

import tkinter as tk

from theme import LIGHT_TOKENS, SPACING, TYPOGRAPHY
from ui_components import (
    Badge,
    Card,
    DistributionChart,
    EmptyState,
    FeatureCard,
    ProgressBar,
    StatCard,
    make_lucide_icon,
)


DEFAULT_THEME = LIGHT_TOKENS


class DashboardPage(tk.Frame):
    """Displays session statistics, Password Security Center launch card, and insights."""

    def __init__(self, parent, on_navigate, tokens=None):
        """Build the dashboard layout strictly from centralized tokens."""
        self.tokens = tokens or LIGHT_TOKENS
        super().__init__(parent, bg=self.tokens["bg"])
        self.on_navigate = on_navigate

        self.stat_labels = {}
        self.stat_cards = {}
        self._lock_icon = make_lucide_icon("lock", self.tokens["text_muted"], size=14)

        self._build_ui()

    def _build_ui(self):
        """Assemble header, 4 KPI stat cards, unified feature card, and 2 insight cards."""
        t = self.tokens
        pad = SPACING["page_pad"]

        container = tk.Frame(self, bg=t["bg"])
        container.pack(fill="both", expand=True, padx=pad, pady=pad)

        # 1) Header Row
        header = tk.Frame(container, bg=t["bg"])
        header.pack(fill="x", pady=(0, 20))

        title_col = tk.Frame(header, bg=t["bg"])
        title_col.pack(side="left")

        tk.Label(
            title_col,
            text="Security Overview",
            font=TYPOGRAPHY["page_title"],
            fg=t["text_heading"],
            bg=t["bg"],
            anchor="w",
        ).pack(anchor="w")

        tk.Label(
            title_col,
            text="Session data only. Nothing is stored.",
            font=TYPOGRAPHY["body"],
            fg=t["text_body"],
            bg=t["bg"],
            anchor="w",
        ).pack(anchor="w", pady=(4, 0))

        Badge(
            header,
            text="100% Offline · Session Only",
            tokens=t,
            tone="primary",
        ).pack(side="right", anchor="n", pady=(4, 0))

        # 2) Stats Row (4 Equal Cards)
        stats_row = tk.Frame(container, bg=t["bg"])
        stats_row.pack(fill="x", pady=(0, 18))
        for col in range(4):
            stats_row.columnconfigure(col, weight=1, uniform="stat_col")

        stat_specs = [
            ("total_registered", "layers", "Total Registered Accounts", "0", "Accepted in session", False),
            ("unique_passwords", "key", "Unique Passwords", "0", "Distinct SHA-256 hashes", False),
            ("rejected_reuse_attempts", "alert", "Rejected Reuse Attempts", "0", "Blocked duplicates", False),
            ("security_status", "shield-check", "Current Security Status", "Idle", "Session status", True),
        ]

        for idx, (key, icon, label, init_val, caption, has_status) in enumerate(stat_specs):
            padx = (0, 12) if idx < 3 else (0, 0)
            card = StatCard(
                stats_row,
                tokens=t,
                icon_name=icon,
                label=label,
                value=init_val,
                caption=caption,
                show_status_dot=has_status,
            )
            card.grid(row=0, column=idx, sticky="nsew", padx=padx)
            self.stat_cards[key] = card
            self.stat_labels[key] = card.value_label

        # 3) Unified Feature Launch Card
        self.center_card = FeatureCard(
            container,
            tokens=t,
            icon_name="shield-check",
            title="Password Security Center",
            description=(
                "Register accounts through one unified workflow: validate password criteria, "
                "evaluate strength score (0-100), block duplicate passwords via SHA-256, and manage session history."
            ),
            status_text="Session: 0 registered accounts · 0 reuse attempts blocked",
            button_text="Open Security Center",
            button_variant="primary",
            on_click=lambda: self.on_navigate("security_center"),
        )
        self.center_card.pack(fill="x", pady=(0, 18))
        self.session_status_label = self.center_card.status_label

        # 4) Insights Row (2 Equal Cards)
        insights_row = tk.Frame(container, bg=t["bg"])
        insights_row.pack(fill="both", expand=True)
        insights_row.columnconfigure(0, weight=1, uniform="ins_col")
        insights_row.columnconfigure(1, weight=1, uniform="ins_col")

        # Left Insight Card: Password Strength Distribution
        dist_card = Card(insights_row, tokens=t, pad=SPACING["card_pad"], hover_lift=True)
        dist_card.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        dist_head = tk.Frame(dist_card.body, bg=t["surface"])
        dist_head.pack(fill="x", pady=(0, 12))

        dist_titles = tk.Frame(dist_head, bg=t["surface"])
        dist_titles.pack(side="left", fill="x", expand=True, padx=(0, 8))

        tk.Label(
            dist_titles,
            text="Password Strength Distribution",
            font=TYPOGRAPHY["card_title"],
            fg=t["text_heading"],
            bg=t["surface"],
        ).pack(anchor="w")

        tk.Label(
            dist_titles,
            text="Score distribution across passwords evaluated this session",
            font=TYPOGRAPHY["body"],
            fg=t["text_body"],
            bg=t["surface"],
            wraplength=300,
            justify="left",
        ).pack(anchor="w")

        self.chart_count_pill = Badge(dist_head, "0 Checked", tokens=t, tone="neutral")
        self.chart_count_pill.pack(side="right", anchor="n")

        self.dist_body = tk.Frame(dist_card.body, bg=t["surface"], height=195)
        self.dist_body.pack(fill="both", expand=True)
        self.dist_body.pack_propagate(False)

        self.dist_empty = EmptyState(
            self.dist_body,
            tokens=t,
            icon_name="bar-chart",
            title="No data yet",
            subtitle="Evaluate a password in Password Security Center to see the distribution",
            action_text="Open Password Security Center →",
            on_action=lambda: self.on_navigate("security_center"),
        )
        self.dist_chart = DistributionChart(self.dist_body, tokens=t, height=165)
        self.dist_empty.place(relx=0, rely=0, relwidth=1, relheight=1)

        # Right Insight Card: Registered Accounts Overview
        reuse_ins = Card(insights_row, tokens=t, pad=SPACING["card_pad"], hover_lift=True)
        reuse_ins.grid(row=0, column=1, sticky="nsew", padx=(10, 0))

        ov_head = tk.Frame(reuse_ins.body, bg=t["surface"])
        ov_head.pack(fill="x", pady=(0, 12))

        tk.Label(
            ov_head,
            text="Session Registration Overview",
            font=TYPOGRAPHY["card_title"],
            fg=t["text_heading"],
            bg=t["surface"],
        ).pack(side="left")

        self.overview_pill = Badge(ov_head, "Empty", tokens=t, tone="neutral")
        self.overview_pill.pack(side="right")

        self.reuse_progress = ProgressBar(reuse_ins.body, tokens=t, height=8)
        self.reuse_progress.pack(fill="x", pady=(0, 8))

        self.reuse_legend_label = tk.Label(
            reuse_ins.body,
            text="Registered: 0   ·   Reuse Blocked: 0",
            font=TYPOGRAPHY["body_medium"],
            fg=t["text_heading"],
            bg=t["surface"],
            anchor="w",
        )
        self.reuse_legend_label.pack(anchor="w", pady=(0, 8))

        self.reuse_body = tk.Frame(reuse_ins.body, bg=t["surface"], height=160)
        self.reuse_body.pack(fill="both", expand=True)
        self.reuse_body.pack_propagate(False)

        self.reuse_empty = EmptyState(
            self.reuse_body,
            tokens=t,
            icon_name="layers",
            title="No accounts registered yet",
            subtitle="Register accounts safely with unique, strong passwords",
            action_text="Open Password Security Center →",
            on_action=lambda: self.on_navigate("security_center"),
        )
        self.reuse_empty.place(relx=0, rely=0, relwidth=1, relheight=1)

        self.reuse_summary_panel = tk.Frame(self.reuse_body, bg=t["surface"])
        self.overview_message = tk.Label(
            self.reuse_summary_panel,
            text="",
            font=TYPOGRAPHY["body"],
            fg=t["text_body"],
            bg=t["surface"],
            wraplength=400,
            justify="left",
            anchor="nw",
        )
        self.overview_message.pack(fill="both", expand=True, anchor="nw")

        footer = tk.Frame(reuse_ins.body, bg=t["surface"])
        footer.pack(fill="x", pady=(10, 0))
        tk.Label(footer, image=self._lock_icon, bg=t["surface"]).pack(side="left", padx=(0, 6))
        tk.Label(
            footer,
            text="Passwords stay in memory only and clear on exit.",
            font=TYPOGRAPHY["caption"],
            fg=t["text_body"],
            bg=t["surface"],
            anchor="w",
        ).pack(side="left")

    def update_stats(self, session_summary, strength_history=None):
        """Refresh dashboard KPIs, distribution chart, and registration overview."""
        t = self.tokens
        total_reg = session_summary["total_registered"]
        unique_pwds = session_summary["unique_passwords"]
        rejected = session_summary["rejected_reuse_attempts"]
        status = session_summary["security_status"]

        self.stat_labels["total_registered"].config(text=str(total_reg))
        self.stat_labels["unique_passwords"].config(text=str(unique_pwds))
        self.stat_labels["rejected_reuse_attempts"].config(text=str(rejected))
        self.stat_labels["security_status"].config(text=status)

        status_card = self.stat_cards["security_status"]
        if status == "Idle":
            status_card.status_badge.set_badge("Idle", "neutral")
            self.stat_labels["security_status"].config(fg=t["text_heading"])
        elif status == "Protected":
            status_card.status_badge.set_badge("● Protected", "success")
            self.stat_labels["security_status"].config(fg=t["success"])
        else:
            status_card.status_badge.set_badge("● Reuse Blocked", "warning")
            self.stat_labels["security_status"].config(fg=t["warning"])

        self.session_status_label.config(
            text=f"Session: {total_reg} registered account(s) · {rejected} reuse attempt(s) blocked",
            fg=t["text_body"] if (total_reg > 0 or rejected > 0) else t["text_muted"],
        )

        # Distribution chart
        history = strength_history or []
        self.chart_count_pill.set_badge(f"{len(history)} Checked", "neutral")
        if history:
            self.dist_empty.place_forget()
            self.dist_chart.place(relx=0, rely=0, relwidth=1, relheight=1)
            self.dist_chart.set_history(history)
        else:
            self.dist_chart.place_forget()
            self.dist_empty.place(relx=0, rely=0, relwidth=1, relheight=1)

        # Session Registration Overview
        self.reuse_legend_label.config(
            text=f"Registered: {total_reg}   ·   Reuse Blocked: {rejected}"
        )
        total_events = total_reg + rejected
        if total_events == 0:
            self.overview_pill.set_badge("Empty", "neutral")
            self.reuse_progress.set_ratios(0.0, 0.0)
            self.reuse_summary_panel.place_forget()
            self.reuse_empty.place(relx=0, rely=0, relwidth=1, relheight=1)
        else:
            self.reuse_empty.place_forget()
            self.reuse_summary_panel.place(relx=0, rely=0, relwidth=1, relheight=1)
            self.reuse_progress.set_ratios(
                total_reg / total_events,
                rejected / total_events,
            )
            if rejected == 0:
                self.overview_pill.set_badge("Protected", "success")
                acct_names = ", ".join(a["account"] for a in session_summary["accounts"])
                self.overview_message.config(
                    text=(
                        f"All {total_reg} registered account(s) passed strength validation and "
                        f"SHA-256 uniqueness checks:\n{acct_names}"
                    ),
                    fg=t["text_heading"],
                )
            else:
                self.overview_pill.set_badge(f"{rejected} Blocked", "warning")
                self.overview_message.config(
                    text=(
                        f"Blocked {rejected} password reuse attempt(s) in this session. "
                        f"{total_reg} accepted account(s) currently have unique passwords."
                    ),
                    fg=t["text_heading"],
                )
