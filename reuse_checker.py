"""In-memory session account management and SHA-256 password reuse detection.

Passwords are converted immediately to SHA-256 digests in memory for duplicate
comparison during the active session. Plaintext passwords are never stored,
logged, printed, or persisted to disk.
"""

import hashlib


class ReuseRiskChecker:
    """Manages accepted session accounts and blocks reused or weak registrations."""

    def __init__(self):
        """Initialize empty in-memory storage for accepted accounts and metrics."""
        # Maps lowercase account key -> {"name": str, "hash": str, "strength": str, "score": int}
        self._entries = {}
        self._rejected_reuse_attempts = 0

    @staticmethod
    def hash_password(password):
        """Return a deterministic SHA-256 hex digest for in-memory comparison."""
        return hashlib.sha256(password.encode("utf-8")).hexdigest()

    def validate_account_name(self, account_name):
        """Validate that account name is non-empty and not already registered."""
        if not isinstance(account_name, str) or not account_name.strip():
            return False, "Please enter a valid account or service name (e.g., Gmail, GitHub)."

        clean_name = account_name.strip()
        normalized_key = clean_name.lower()
        if normalized_key in self._entries:
            existing_name = self._entries[normalized_key]["name"]
            return (
                False,
                f"Account '{existing_name}' is already registered in this session. "
                "Remove it first or use a distinct name.",
            )
        return True, clean_name

    def find_reused_account(self, password):
        """Return the existing account name sharing `password`'s SHA-256 hash, or None."""
        pwd_hash = self.hash_password(password)
        for entry in self._entries.values():
            if entry["hash"] == pwd_hash:
                return entry["name"]
        return None

    def register_account(self, account_name, password, analyzer):
        """Run the unified 6-step validation, strength, reuse, and registration workflow.

        Returns a structured non-sensitive result dict without storing plaintext passwords
        or saving rejected accounts/hashes.
        """
        # Step 1: Validate account name
        name_ok, name_or_error = self.validate_account_name(account_name)
        if not name_ok:
            return {
                "accepted": False,
                "stage": "account",
                "status": "INVALID ACCOUNT NAME",
                "message": name_or_error,
                "analysis": None,
                "reused_with": None,
            }
        clean_name = name_or_error

        # Step 2-4: Validate password & compute strength score
        analysis = analyzer.analyze_password(password)
        if not analysis["valid"]:
            return {
                "accepted": False,
                "stage": "password",
                "status": "INVALID PASSWORD",
                "message": analysis["error"],
                "analysis": analysis,
                "reused_with": None,
            }

        if analysis["strength"] == "Weak":
            return {
                "accepted": False,
                "stage": "strength",
                "status": "WEAK PASSWORD REJECTED",
                "message": (
                    f"Weak password rejected (Score: {analysis['score']}/100). "
                    "Address the failed requirements below before registering."
                ),
                "analysis": analysis,
                "reused_with": None,
            }

        # Step 5: Password reuse detection (only after strength check passes)
        matched_account = self.find_reused_account(password)
        if matched_account is not None:
            self._rejected_reuse_attempts += 1
            return {
                "accepted": False,
                "stage": "reuse",
                "status": "PASSWORD REUSE DETECTED",
                "message": (
                    f"PASSWORD REUSE DETECTED — This password is already being used for "
                    f"'{matched_account}'. Submission rejected; please enter a different password."
                ),
                "analysis": analysis,
                "reused_with": matched_account,
            }

        # Step 6: Successful registration (store SHA-256 hash only in memory)
        pwd_hash = self.hash_password(password)
        self._entries[clean_name.lower()] = {
            "name": clean_name,
            "hash": pwd_hash,
            "strength": analysis["strength"],
            "score": analysis["score"],
        }

        return {
            "accepted": True,
            "stage": "accepted",
            "status": "PASSWORD ACCEPTED — ACCOUNT REGISTERED SUCCESSFULLY",
            "message": (
                f"PASSWORD ACCEPTED — Account '{clean_name}' registered successfully "
                f"({analysis['strength']}, {analysis['score']}/100)."
            ),
            "analysis": analysis,
            "reused_with": None,
        }

    def remove_account(self, account_name):
        """Remove an accepted account and its SHA-256 hash from session memory."""
        if not isinstance(account_name, str) or not account_name.strip():
            return False
        normalized_key = account_name.strip().lower()
        if normalized_key in self._entries:
            del self._entries[normalized_key]
            return True
        return False

    def clear_all(self):
        """Clear all accepted accounts, hashes, and rejection counters from memory."""
        self._entries.clear()
        self._rejected_reuse_attempts = 0

    def get_account_names(self):
        """Return all currently accepted account display names."""
        return [entry["name"] for entry in self._entries.values()]

    def get_session_summary(self):
        """Return non-sensitive session metrics and accepted account history rows."""
        total_registered = len(self._entries)
        unique_hashes = {entry["hash"] for entry in self._entries.values()}
        unique_passwords = len(unique_hashes)
        rejected = self._rejected_reuse_attempts

        if total_registered == 0 and rejected == 0:
            security_status = "Idle"
        elif rejected > 0:
            security_status = "Reuse Blocked"
        else:
            security_status = "Protected"

        accounts = [
            {
                "account": entry["name"],
                "strength": entry["strength"],
                "score": entry["score"],
                "strength_display": f"{entry['strength']} ({entry['score']}/100)",
                "security_status": "Verified · Unique",
            }
            for entry in self._entries.values()
        ]

        return {
            "total_registered": total_registered,
            "unique_passwords": unique_passwords,
            "rejected_reuse_attempts": rejected,
            "security_status": security_status,
            "accounts": accounts,
        }
