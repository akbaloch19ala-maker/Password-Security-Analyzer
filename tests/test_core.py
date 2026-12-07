"""Comprehensive unit and GUI integration tests for the Unified Password Security Center."""

import hashlib
import json
import os
import sys
import tempfile
import tkinter as tk
import unittest

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

import gui
from password_analyzer import PasswordAnalyzer
from reuse_checker import ReuseRiskChecker


class TestPasswordAnalyzer(unittest.TestCase):
    """Tests covering password strength validation, scoring, and suggestions."""

    def setUp(self):
        self.analyzer = PasswordAnalyzer()

    def test_weak_passwords(self):
        for pwd in ("12345", "abc", "password", "Ab1!", "aaaaaaaaaaaa"):
            result = self.analyzer.analyze_password(pwd)
            self.assertTrue(result["valid"])
            self.assertEqual(result["strength"], "Weak")
            self.assertGreater(len(result["suggestions"]), 0)

    def test_medium_passwords(self):
        for pwd in ("Hello123", "Example@123", "Pass@123"):
            result = self.analyzer.analyze_password(pwd)
            self.assertTrue(result["valid"])
            self.assertEqual(result["strength"], "Medium")

    def test_strong_passwords_and_disclaimer(self):
        for pwd in ("CyberSec@2026!", "MyStr0ng#Pass9"):
            result = self.analyzer.analyze_password(pwd)
            self.assertTrue(result["valid"])
            self.assertEqual(result["strength"], "Strong")
            self.assertEqual(result["length_status"], "Good")
            self.assertTrue(all(result["criteria"].values()))
            self.assertIn("does not guarantee complete security", result["disclaimer"])

    def test_empty_and_invalid_inputs(self):
        for bad_input in ("", "   ", None, 12345):
            result = self.analyzer.analyze_password(bad_input)
            self.assertFalse(result["valid"])
            self.assertIsNotNone(result["error"])


class TestUnifiedRegistrationWorkflow(unittest.TestCase):
    """Tests covering the 6-step unified validation, strength, reuse, and registration flow."""

    def setUp(self):
        self.analyzer = PasswordAnalyzer()
        self.checker = ReuseRiskChecker()

    def test_empty_and_duplicate_account_names_rejected(self):
        res = self.checker.register_account("", "CyberSec@2026!", self.analyzer)
        self.assertFalse(res["accepted"])
        self.assertEqual(res["stage"], "account")

        ok = self.checker.register_account("Gmail", "CyberSec@2026!", self.analyzer)
        self.assertTrue(ok["accepted"])

        dup = self.checker.register_account("gmail", "AnotherStrong#99", self.analyzer)
        self.assertFalse(dup["accepted"])
        self.assertEqual(dup["stage"], "account")
        self.assertEqual(self.checker.get_session_summary()["total_registered"], 1)

    def test_weak_password_rejected_before_reuse_check(self):
        res = self.checker.register_account("Gmail", "12345", self.analyzer)
        self.assertFalse(res["accepted"])
        self.assertEqual(res["stage"], "strength")
        summary = self.checker.get_session_summary()
        self.assertEqual(summary["total_registered"], 0)
        self.assertEqual(summary["rejected_reuse_attempts"], 0)

    def test_password_reuse_detected_and_rejected(self):
        first = self.checker.register_account("Gmail", "CyberSec@2026!", self.analyzer)
        self.assertTrue(first["accepted"])
        self.assertIn("PASSWORD ACCEPTED", first["status"])

        second = self.checker.register_account("GitHub", "CyberSec@2026!", self.analyzer)
        self.assertFalse(second["accepted"])
        self.assertEqual(second["stage"], "reuse")
        self.assertEqual(second["status"], "PASSWORD REUSE DETECTED")
        self.assertEqual(second["reused_with"], "Gmail")

        # Rejected account must NOT appear in accepted list
        summary = self.checker.get_session_summary()
        self.assertEqual(summary["total_registered"], 1)
        self.assertEqual(summary["unique_passwords"], 1)
        self.assertEqual(summary["rejected_reuse_attempts"], 1)
        self.assertEqual(summary["security_status"], "Reuse Blocked")
        self.assertNotIn("GitHub", self.checker.get_account_names())

    def test_remove_account_also_removes_hash(self):
        self.checker.register_account("Gmail", "CyberSec@2026!", self.analyzer)
        self.assertTrue(self.checker.remove_account("Gmail"))
        self.assertEqual(self.checker.get_session_summary()["total_registered"], 0)

        # Since Gmail's hash was removed, another account may now use that password cleanly
        res = self.checker.register_account("GitHub", "CyberSec@2026!", self.analyzer)
        self.assertTrue(res["accepted"])

    def test_clear_all_resets_accounts_and_counters(self):
        self.checker.register_account("Gmail", "CyberSec@2026!", self.analyzer)
        self.checker.register_account("Facebook", "CyberSec@2026!", self.analyzer)
        self.checker.clear_all()

        summary = self.checker.get_session_summary()
        self.assertEqual(summary["total_registered"], 0)
        self.assertEqual(summary["unique_passwords"], 0)
        self.assertEqual(summary["rejected_reuse_attempts"], 0)
        self.assertEqual(summary["security_status"], "Idle")

    def test_no_plaintext_passwords_or_hashes_exposed(self):
        secret = "SuperSecret!9988"
        self.checker.register_account("Banking", secret, self.analyzer)
        expected_hash = hashlib.sha256(secret.encode("utf-8")).hexdigest()

        stored = list(self.checker._entries.values())[0]
        self.assertEqual(stored["hash"], expected_hash)
        self.assertNotIn(secret, json.dumps(self.checker._entries))

        summary = self.checker.get_session_summary()
        self.assertNotIn(secret, json.dumps(summary))
        self.assertNotIn(expected_hash, json.dumps(summary))


class TestSettingsAndUnifiedGUI(unittest.TestCase):
    """End-to-end tests for JSON settings and the unified Password Security Center GUI."""

    def test_settings_never_store_passwords_and_handle_corrupt_json(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            corrupt_path = os.path.join(tmpdir, "settings.json")
            with open(corrupt_path, "w", encoding="utf-8") as f:
                f.write("{invalid json")

            orig_writable = gui.get_writable_settings_path
            orig_resource = gui.get_resource_path
            try:
                gui.get_writable_settings_path = lambda: corrupt_path
                gui.get_resource_path = lambda rel: os.path.join(tmpdir, rel)

                loaded = gui.load_settings()
                self.assertEqual(loaded["app_name"], "Password Security Analyzer")

                dirty = dict(loaded)
                dirty["password"] = "ShouldNeverBeSaved"
                self.assertTrue(gui.save_settings(dirty))

                with open(corrupt_path, "r", encoding="utf-8") as f:
                    saved_text = f.read()
                self.assertNotIn("ShouldNeverBeSaved", saved_text)
            finally:
                gui.get_writable_settings_path = orig_writable
                gui.get_resource_path = orig_resource

    def test_unified_gui_workflow_and_cleanup(self):
        root = tk.Tk()
        root.withdraw()
        app = gui.PasswordSecurityApp(root)
        try:
            # Verify redundant navigation pages are removed
            self.assertEqual(
                set(app.pages.keys()),
                {"dashboard", "security_center", "tips", "about"},
            )

            app.show_page("security_center")
            sc = app.pages["security_center"]
            sc.settings["confirm_before_clear"] = False

            # Visibility toggle works
            self.assertEqual(sc.password_entry.cget("show"), "•")
            sc.toggle_visibility()
            self.assertEqual(sc.password_entry.cget("show"), "")
            sc.toggle_visibility()
            self.assertEqual(sc.password_entry.cget("show"), "•")

            # 1) Weak password rejected
            sc.account_var.set("Gmail")
            sc.password_var.set("12345")
            outcome = sc.submit_registration()
            self.assertFalse(outcome["accepted"])
            self.assertEqual(outcome["stage"], "strength")
            self.assertEqual(len(sc.tree.get_children()), 0)

            # 2) Strong password accepted
            sc.account_var.set("Gmail")
            sc.password_var.set("CyberSec@2026!")
            outcome = sc.submit_registration()
            self.assertTrue(outcome["accepted"])
            self.assertEqual(sc.password_var.get(), "")
            self.assertEqual(len(sc.tree.get_children()), 1)

            # 3) Duplicate password rejected and password input cleared
            sc.account_var.set("GitHub")
            sc.password_var.set("CyberSec@2026!")
            outcome = sc.submit_registration()
            self.assertFalse(outcome["accepted"])
            self.assertEqual(outcome["stage"], "reuse")
            self.assertEqual(sc.password_var.get(), "")
            self.assertEqual(sc.result_title.cget("text"), "PASSWORD REUSE DETECTED")
            self.assertEqual(len(sc.tree.get_children()), 1)

            # 4) Unique second account accepted
            sc.account_var.set("GitHub")
            sc.password_var.set("GitHub#Unique99")
            outcome = sc.submit_registration()
            self.assertTrue(outcome["accepted"])
            self.assertEqual(len(sc.tree.get_children()), 2)

            # Verify no passwords appear in account history table
            for iid in sc.tree.get_children():
                row_text = " ".join(str(v) for v in sc.tree.item(iid, "values"))
                self.assertNotIn("CyberSec@2026!", row_text)
                self.assertNotIn("GitHub#Unique99", row_text)

            # Verify Dashboard statistics updated immediately
            dash = app.pages["dashboard"]
            self.assertEqual(dash.stat_labels["total_registered"].cget("text"), "2")
            self.assertEqual(dash.stat_labels["unique_passwords"].cget("text"), "2")
            self.assertEqual(dash.stat_labels["rejected_reuse_attempts"].cget("text"), "1")
            self.assertEqual(dash.stat_labels["security_status"].cget("text"), "Reuse Blocked")

            # Remove selected account
            first_iid = sc.tree.get_children()[0]
            sc.tree.selection_set(first_iid)
            sc.remove_selected_account()
            self.assertEqual(dash.stat_labels["total_registered"].cget("text"), "1")

            # Clear session
            sc.clear_session_accounts()
            self.assertEqual(dash.stat_labels["total_registered"].cget("text"), "0")
            self.assertEqual(dash.stat_labels["rejected_reuse_attempts"].cget("text"), "0")

            # Search & navigation checks
            app.search_var.set("center")
            app._run_search()
            self.assertEqual(app.current_page_name, "security_center")

            app._toggle_notifications()
            self.assertIsNotNone(app._notif_popup)
            app._toggle_notifications()

            app.on_close()
            self.assertEqual(app.reuse_checker.get_account_names(), [])
            self.assertEqual(app.strength_history, [])
        finally:
            try:
                root.destroy()
            except tk.TclError:
                pass


if __name__ == "__main__":
    unittest.main()
