# Password Security Analyzer with Reuse Risk Checker

An offline desktop application built with **Python 3**, **Tkinter/ttk**, and **Pillow** featuring a clean white-and-teal SaaS interface to evaluate password strength and detect password reuse across multiple user accounts.

Developed as a first-semester **Bachelor's in Cyber Security** project under the **Programming Fundamentals** subject.

---

## 1. Objectives

- Practice core Python programming fundamentals: variables, data types, conditionals, loops, functions, lists, dictionaries, exception handling, and JSON file handling.
- Apply straightforward Object-Oriented Programming (OOP) principles using clear classes (`PasswordAnalyzer`, `ReuseRiskChecker`, `DashboardPage`, and `PasswordSecurityApp`).
- Build a polished, multi-page desktop GUI with Tkinter inside a single main window.
- Demonstrate practical cybersecurity concepts such as password strength factors, avoiding predictable patterns, and detecting password reuse risks without storing plaintext credentials.

---

## 2. Key Features

### 1. Home Dashboard (`dashboard.py`)
- **Top Statistics Section**: Four rounded white cards (`Total Accounts`, `Unique Passwords`, `Reused Passwords`, `Security Status`) with icons, status pills, and circular progress indicators.
- **Middle Feature Cards**: Prominent launch cards with custom cybersecurity illustrations for **Password Strength Analyzer** and **Password Reuse Risk Checker**.
- **Bottom Analytics & Overview**: Live **Password Strength Distribution** rounded bar chart (generated strictly from passwords analyzed in the current session, with an honest empty state when none are checked) and **Account Reuse Overview** with unique vs. shared split bar and reuse warnings.

### 2. Password Strength Analyzer (`password_analyzer.py`)
- Evaluates passwords offline using regular expressions (`re`) and length rules:
  - Length: `< 8` (Weak), `8–11` (Acceptable), `12+` (Good)
  - Uppercase letters (`A–Z`)
  - Lowercase letters (`a–z`)
  - Numbers (`0–9`)
  - Special characters (`!@#$...`)
  - Predictable patterns (common passwords, repeated characters, keyboard/number sequences)
- Displays a circular progress score gauge (`0–100`), horizontal progress meter, classification badge (`Weak`, `Medium`, `Strong`), criterion-by-criterion checklist, and improvement suggestions.
- Includes a **Show / Hide** password visibility toggle and an explicit educational notice reminding users that a `Strong` score does not guarantee complete immunity to breaches or reuse risks.

### 3. Password Reuse Risk Checker (`reuse_checker.py`)
- Allows users to enter multiple accounts and their passwords during a session.
- Converts passwords immediately into **SHA-256** hashes in memory (`hashlib.sha256`) for duplicate comparison.
- Never saves passwords to disk and never displays password values in tables or warnings.
- Detects shared passwords across accounts and computes risk levels:
  - **No Reuse Detected**: Every account has a unique password.
  - **Low Risk**: One password is shared across 2 accounts.
  - **Medium Risk**: Multiple separate pairs of accounts share passwords.
  - **High Risk**: 3 or more accounts share the same password (or widespread reuse across 5+ accounts / 3+ groups).
- Supports removing individual accounts or clearing all session data (with automatic memory cleanup on exit).

### 4. Navigation, Search, Notifications, Security Tips & About (`gui.py`)
- **Deep Teal Sidebar (`#087F73`)**: White active navigation pill, consistent white icons, and a minimal offline mode footer indicator.
- **Pure White Top Navbar**: Functional search bar (jumps to pages or highlights matching session accounts), breadcrumb title, offline session badge, and live notification bell alerts.
- **Security Tips & About**: Practical password advice cards and non-sensitive JSON preferences saved in `data/settings.json`.

---

## 3. Technologies Used

- **Python 3** (100% offline execution)
- **Tkinter & ttk** for desktop windowing and structured tables
- **Pillow (`PIL`)** for rounded white cards with soft drop shadows, anti-aliased circular progress rings, icons, and feature illustrations
- **`hashlib`** for deterministic in-memory SHA-256 comparison
- **`re`** for regular-expression character and pattern validation
- **`json`** for saving and loading non-sensitive UI preferences
- **`unittest`** for automated core and GUI testing

---

## 4. Project Structure

```text
PasswordSecurityAnalyzer/
│
├── main.py                  # Application entry point
├── password_analyzer.py     # PasswordAnalyzer class (strength rules & suggestions)
├── reuse_checker.py         # ReuseRiskChecker class (SHA-256 reuse detection)
├── dashboard.py             # DashboardPage class (stat cards, banners, charts)
├── ui_components.py         # Pillow rounded cards, circular rings, buttons, icons
├── gui.py                   # PasswordSecurityApp & page UI classes + JSON settings
├── data/
│   └── settings.json        # Non-sensitive app preferences (no passwords stored)
├── assets/
│   └── icons/               # Window and shield icon assets
├── tests/
│   └── test_core.py         # Unit and GUI integration tests
├── README.md                # Project documentation
└── requirements.txt         # Runtime & packaging dependencies
```

---

## 5. How to Run the Application

1. Ensure **Python 3.8+** (with Tkinter) is installed on Windows.
2. Install Pillow if not already installed:

```bash
pip install -r requirements.txt
```

3. Run the application from the project folder:

```bash
python main.py
```

### Running Automated Tests

To verify all core logic, edge cases, and GUI workflows:

```bash
python -m unittest discover -s tests -v
```

---

## 6. How to Create a Standalone Windows Executable (.exe)

1. Install PyInstaller on the developer machine:

```bash
pip install pyinstaller
```

2. Build the single-file windowed executable:

```bash
pyinstaller --onefile --windowed --name PasswordSecurityAnalyzer main.py
```

3. *(Optional)* To bundle the custom icon and default settings file inside the executable on Windows:

```bash
pyinstaller --onefile --windowed --name PasswordSecurityAnalyzer --icon=assets/icons/app_icon.ico --add-data "assets;assets" --add-data "data;data" main.py
```

4. Find the generated `PasswordSecurityAnalyzer.exe` inside the `dist/` folder. It runs on target Windows computers without requiring Python to be installed.

---

## 7. How Each Class Works

1. **`PasswordAnalyzer` (`password_analyzer.py`)**
   - Uses `__init__` to set length thresholds (`8` acceptable, `12` good).
   - `check_length()`, `check_character_types()`, and `check_predictable_pattern()` inspect the input password.
   - `calculate_score()`, `classify_strength()`, and `generate_suggestions()` combine the results into a structured dictionary returned by `analyze_password()`.

2. **`ReuseRiskChecker` (`reuse_checker.py`)**
   - Stores session accounts in an internal dictionary mapping normalized account names to `{"name": ..., "hash": sha256_hex}`.
   - `add_account()` validates empty/duplicate account names, hashes the password with SHA-256, and stores only the hash.
   - `find_reused_groups()` loops over stored entries to group accounts sharing identical hashes.
   - `calculate_risk_level()` and `analyze_reuse()` compute risk status, readable warnings, and non-sensitive table data.
   - `remove_account()` and `clear_all()` clean up entries from memory.

3. **`DashboardPage` (`dashboard.py`) & Design Tokens (`ui_components.py`)**
   - `COLORS`, `TYPOGRAPHY`, and `TOKENS` define a disciplined teal-and-white design system shared across all pages.
   - `RoundedCard`, `CircularProgress`, `PillButton`, and `StrengthDistributionChart` render crisp white cards, restrained circular rings, primary/secondary buttons, and session charts.
   - `DashboardPage.update_stats()` refreshes circular rings, counts, bar charts, and reuse warnings dynamically from session data without fabricated stats.

4. **`PasswordSecurityApp` (`gui.py`)**
   - Initializes the single Tkinter root window, applies the clean `ttk.Style`, builds the deep teal sidebar, white top navbar, and scrollable page frames (`DashboardPage`, `PasswordAnalyzerPage`, `ReuseCheckerPage`, `SecurityTipsPage`, `AboutPage`), switches pages with `show_page()`, and calls `on_close()` to clear all session password data before exit.

---

## 8. Security Limitations & Privacy Notice

- This application is an **educational project**, not a professional password auditing or enterprise security suite.
- Deterministic SHA-256 hashing is used **strictly for in-memory duplicate comparison during a session**. Production credential storage systems must use salted, memory-hard key derivation functions such as **Argon2** or **bcrypt**.
- Password analysis checks structural strength and a small offline list of common weak passwords; it cannot verify whether a password has appeared in real-world online data breaches (since the app runs completely offline).
- All session data is cleared from memory when clicking **Clear All** or closing the application, and no passwords are ever written to `data/settings.json` or console logs.
