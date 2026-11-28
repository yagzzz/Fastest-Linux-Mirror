#!/usr/bin/env python3
"""
MirrorBench GUI – Double-click entry point.

Usage:
    python mirrorbench_gui.py          # launch GUI
    python mirrorbench_gui.py --help   # show help
"""
from __future__ import annotations

import sys
import os

# Ensure the project root is on sys.path when run directly
_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)


def _check_deps() -> bool:
    """Return True if all required packages are available."""
    missing = []
    try:
        import PyQt6  # noqa: F401
    except ImportError:
        missing.append("PyQt6")

    if missing:
        msg = (
            "MirrorBench requires the following Python packages:\n\n"
            + "\n".join(f"  • {p}" for p in missing)
            + "\n\nInstall with:\n"
            + f"  pip install {' '.join(missing)}\n"
        )
        # Try GUI error dialog first
        try:
            import tkinter as tk
            from tkinter import messagebox
            root = tk.Tk()
            root.withdraw()
            messagebox.showerror("MirrorBench – Missing Dependencies", msg)
            root.destroy()
        except Exception:
            print(msg, file=sys.stderr)
        return False
    return True


def main() -> None:
    if "--help" in sys.argv or "-h" in sys.argv:
        print(
            "MirrorBench – Multi-distro mirror speed tester\n"
            "\n"
            "Usage:\n"
            "  python mirrorbench_gui.py        Launch the GUI\n"
            "  python mirrorbench_gui.py --help This help message\n"
            "\n"
            "Requirements: PyQt6\n"
            "  pip install PyQt6\n"
        )
        sys.exit(0)

    if not _check_deps():
        sys.exit(1)

    from PyQt6.QtWidgets import QApplication
    from PyQt6.QtCore import Qt
    from PyQt6.QtGui import QIcon

    # High DPI support
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )

    app = QApplication(sys.argv)
    app.setApplicationName("MirrorBench")
    app.setApplicationVersion("1.1.0")
    app.setOrganizationName("MirrorBench")

    # Set app icon if available
    icon_path = os.path.join(_HERE, "mirrorbench", "gui", "icon.png")
    if os.path.exists(icon_path):
        app.setWindowIcon(QIcon(icon_path))

    from mirrorbench.gui.main_window import MainWindow
    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
