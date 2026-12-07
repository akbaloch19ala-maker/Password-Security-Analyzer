"""Password strength evaluation module for Password Security Analyzer.

This module uses Python regular expressions (`re`) and standard library logic
to evaluate password length, character variety, and predictable patterns.
All analysis runs completely offline in memory.
"""

import re


class PasswordAnalyzer:
    """Evaluates password strength and generates beginner-friendly suggestions."""

    # Small built-in set of well-known weak passwords for offline checks.
    COMMON_PASSWORDS = {
        "password",
        "password1",
        "password123",
        "pass1234",
        "123456",
        "1234567",
        "12345678",
        "123456789",
        "1234567890",
        "qwerty",
        "qwerty123",
        "abc123",
        "admin",
        "admin123",
        "letmein",
        "welcome",
        "welcome123",
        "iloveyou",
        "test1234",
        "111111",
        "000000",
        "monkey",
        "dragon",
        "football",
        "sunshine",
    }

    COMMON_SEQUENCES = (
        "01234",
        "12345",
        "23456",
        "34567",
        "45678",
        "56789",
        "67890",
        "abcde",
        "bcdef",
        "cdefg",
        "defgh",
        "qwerty",
        "asdfg",
        "zxcvb",
    )

    EDUCATIONAL_DISCLAIMER = (
        "Note: A 'Strong' score means the password meets basic length and complexity "
        "criteria. It does not guarantee complete security against breaches, phishing, "
        "or password reuse."
    )

    def __init__(self, acceptable_length=8, good_length=12):
        """Initialize length thresholds used during evaluation."""
        self.acceptable_length = acceptable_length
        self.good_length = good_length

    def check_length(self, password):
        """Evaluate password length and return (status_label, points, length)."""
        length = len(password)
        if length < self.acceptable_length:
            return "Weak", 10, length
        if length < self.good_length:
            return "Acceptable", 20, length
        return "Good", 40, length

    def check_character_types(self, password):
        """Check whether password includes uppercase, lowercase, numbers, and symbols."""
        return {
            "uppercase": bool(re.search(r"[A-Z]", password)),
            "lowercase": bool(re.search(r"[a-z]", password)),
            "numbers": bool(re.search(r"[0-9]", password)),
            "special": bool(re.search(r"[^A-Za-z0-9\s]", password)),
        }

    def check_predictable_pattern(self, password):
        """Detect common weak passwords, repeated characters, and simple sequences."""
        issues = []
        lowered = password.lower().strip()

        if lowered in self.COMMON_PASSWORDS:
            issues.append("Matches a commonly used password.")

        if re.search(r"(.)\1{3,}", password):
            issues.append("Contains 4 or more identical characters in a row.")

        for sequence in self.COMMON_SEQUENCES:
            if sequence in lowered or sequence[::-1] in lowered:
                issues.append("Contains a predictable keyboard or number sequence.")
                break

        return len(issues) > 0, issues

    def calculate_score(self, length_points, criteria, has_pattern_issue, length):
        """Compute an integer score from 0 to 100 based on criteria and penalties."""
        score = length_points

        for passed in criteria.values():
            if passed:
                score += 15

        if has_pattern_issue:
            score -= 25

        # Passwords shorter than 8 characters remain Weak even if all char types exist.
        if length < self.acceptable_length:
            score = min(score, 39)

        # Passwords using only one character category (e.g. all lowercase) stay Weak.
        variety_count = sum(1 for passed in criteria.values() if passed)
        if variety_count <= 1:
            score = min(score, 40)

        return max(0, min(100, score))

    def classify_strength(self, score, length, criteria):
        """Classify overall strength as Weak, Medium, or Strong."""
        variety_count = sum(1 for passed in criteria.values() if passed)

        if length < self.acceptable_length or variety_count <= 1 or score < 50:
            return "Weak"
        if score < 85:
            return "Medium"
        return "Strong"

    def generate_suggestions(self, length_status, criteria, pattern_issues, strength):
        """Create clear, educational suggestions to improve password quality."""
        suggestions = []

        if length_status == "Weak":
            suggestions.append(
                f"Use at least {self.acceptable_length} characters (12 or more is recommended)."
            )
        elif length_status == "Acceptable":
            suggestions.append(
                f"Increase length to {self.good_length}+ characters for stronger protection."
            )

        if not criteria["uppercase"]:
            suggestions.append("Add uppercase letters (A-Z).")
        if not criteria["lowercase"]:
            suggestions.append("Add lowercase letters (a-z).")
        if not criteria["numbers"]:
            suggestions.append("Include numbers (0-9).")
        if not criteria["special"]:
            suggestions.append("Include special characters (such as !, @, #, $, %).")

        if pattern_issues:
            suggestions.append("Avoid common passwords, repeated characters, and obvious sequences.")

        if not suggestions and strength == "Strong":
            suggestions.append(
                "Good structure! Make sure this password is unique to a single account."
            )

        return suggestions

    def analyze_password(self, password):
        """Run full strength evaluation on a password without storing or logging it."""
        if not isinstance(password, str) or not password or not password.strip():
            return {
                "valid": False,
                "error": "Please enter a non-empty password to analyze.",
                "length": 0,
                "length_status": "Weak",
                "criteria": {
                    "uppercase": False,
                    "lowercase": False,
                    "numbers": False,
                    "special": False,
                },
                "pattern_ok": False,
                "pattern_issues": [],
                "score": 0,
                "strength": "Weak",
                "suggestions": ["Enter a password to view improvement suggestions."],
                "disclaimer": self.EDUCATIONAL_DISCLAIMER,
            }

        length_status, length_points, length = self.check_length(password)
        criteria = self.check_character_types(password)
        has_pattern_issue, pattern_issues = self.check_predictable_pattern(password)
        score = self.calculate_score(length_points, criteria, has_pattern_issue, length)
        strength = self.classify_strength(score, length, criteria)
        suggestions = self.generate_suggestions(
            length_status, criteria, pattern_issues, strength
        )

        return {
            "valid": True,
            "error": None,
            "length": length,
            "length_status": length_status,
            "criteria": criteria,
            "pattern_ok": not has_pattern_issue,
            "pattern_issues": pattern_issues,
            "score": score,
            "strength": strength,
            "suggestions": suggestions,
            "disclaimer": self.EDUCATIONAL_DISCLAIMER,
        }
