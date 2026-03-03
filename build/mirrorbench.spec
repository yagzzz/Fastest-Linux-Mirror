# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller spec for MirrorBench.

Build:
    pyinstaller build/mirrorbench.spec

Output: dist/mirrorbench_gui (single-folder) or dist/mirrorbench_gui (onefile).
Switch onefile=True below for a single binary.
"""

import os
from pathlib import Path

_ROOT = Path(SPECPATH).parent   # repo root

block_cipher = None

a = Analysis(
    [str(_ROOT / "mirrorbench_gui.py")],
    pathex=[str(_ROOT)],
    binaries=[],
    datas=[
        # Include the whole mirrorbench package
        (str(_ROOT / "mirrorbench"), "mirrorbench"),
    ],
    hiddenimports=[
        "mirrorbench.providers.ubuntu",
        "mirrorbench.providers.debian",
        "mirrorbench.providers.arch",
        "mirrorbench.providers.fedora",
        "mirrorbench.providers.opensuse",
        "mirrorbench.providers.mint",
        "mirrorbench.gui.main_window",
        "mirrorbench.gui.table_model",
        "mirrorbench.gui.theme",
        "mirrorbench.gui.clipboard",
        "mirrorbench.core.models",
        "mirrorbench.core.tester",
        "mirrorbench.core.runner",
        "mirrorbench.core.sorter",
        "PyQt6.QtWidgets",
        "PyQt6.QtCore",
        "PyQt6.QtGui",
        "PyQt6.sip",
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=["tkinter", "matplotlib", "numpy", "pandas", "scipy"],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

# ── Single-file build (recommended for distribution) ──
exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name="mirrorbench_gui",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,          # no terminal window on Windows
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    # icon="mirrorbench/gui/icon.ico",   # uncomment when icon is present
)
