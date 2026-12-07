"""Entry point for the Password Security Analyzer desktop application."""

import ctypes
import sys
import tkinter as tk

from gui import PasswordSecurityApp


def _enable_windows_hidpi():
    """Enable sharp High-DPI rendering on Windows before creating the Tk root."""
    if sys.platform == "win32":
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            try:
                ctypes.windll.user32.SetProcessDPIAware()
            except Exception:
                pass


def main():
    """Initialize the main Tkinter window and run the application loop."""
    _enable_windows_hidpi()
    root = tk.Tk()
    PasswordSecurityApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
