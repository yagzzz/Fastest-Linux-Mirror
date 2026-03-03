"""
Dark theme definitions for MirrorBench GUI.
"""
from __future__ import annotations

# ── Palette ────────────────────────────────────────────────────────────────
BG_WINDOW      = "#1e1e2e"
BG_WIDGET      = "#2a2a3d"
BG_TABLE       = "#252535"
BG_TABLE_ALT   = "#2d2d40"
BG_HEADER      = "#1a1a2a"
BG_SELECTED    = "#3d5a80"
BG_TOP10       = "#1e3a2f"    # subtle green for top-10 highlight
BG_TESTING     = "#2a2a1e"    # subtle yellow while testing
BG_ERROR       = "#3a1e1e"    # subtle red for errors

FG_PRIMARY     = "#cdd6f4"
FG_SECONDARY   = "#a6adc8"
FG_DIM         = "#6c7086"
FG_ACCENT      = "#89b4fa"    # blue accent
FG_GREEN       = "#a6e3a1"
FG_YELLOW      = "#f9e2af"
FG_RED         = "#f38ba8"
FG_SPEED       = "#89dceb"    # cyan for speed values

BORDER_COLOR   = "#45475a"
BUTTON_BG      = "#313244"
BUTTON_HOVER   = "#45475a"
BUTTON_APPLY   = "#1e6b3c"
BUTTON_APPLY_H = "#2a8a50"
BUTTON_CANCEL  = "#6c3333"
BUTTON_CANCEL_H= "#8a4444"
BUTTON_START   = "#1a4a7a"
BUTTON_START_H = "#2a5e9e"
BUTTON_STOP    = "#7a3a1a"
BUTTON_STOP_H  = "#9e4e2a"

STATUS_BAR_BG  = "#181825"

FONT_FAMILY    = "Noto Sans, Segoe UI, Ubuntu, sans-serif"
FONT_SIZE      = 13
FONT_SIZE_SM   = 11
FONT_SIZE_LG   = 15


STYLESHEET = f"""
QMainWindow, QDialog {{
    background-color: {BG_WINDOW};
    color: {FG_PRIMARY};
}}
QWidget {{
    background-color: {BG_WINDOW};
    color: {FG_PRIMARY};
    font-family: {FONT_FAMILY};
    font-size: {FONT_SIZE}px;
}}
QGroupBox {{
    border: 1px solid {BORDER_COLOR};
    border-radius: 6px;
    margin-top: 8px;
    padding: 6px 4px;
    color: {FG_SECONDARY};
    font-size: {FONT_SIZE_SM}px;
}}
QGroupBox::title {{
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 4px;
}}
QComboBox {{
    background-color: {BG_WIDGET};
    border: 1px solid {BORDER_COLOR};
    border-radius: 4px;
    padding: 4px 8px;
    color: {FG_PRIMARY};
    min-width: 140px;
}}
QComboBox::drop-down {{
    border: none;
    width: 20px;
}}
QComboBox::down-arrow {{
    image: none;
    border-left: 5px solid transparent;
    border-right: 5px solid transparent;
    border-top: 6px solid {FG_SECONDARY};
    margin-right: 6px;
}}
QComboBox QAbstractItemView {{
    background-color: {BG_WIDGET};
    border: 1px solid {BORDER_COLOR};
    color: {FG_PRIMARY};
    selection-background-color: {BG_SELECTED};
}}
QPushButton {{
    background-color: {BUTTON_BG};
    border: 1px solid {BORDER_COLOR};
    border-radius: 5px;
    padding: 6px 16px;
    color: {FG_PRIMARY};
    font-weight: 500;
}}
QPushButton:hover {{
    background-color: {BUTTON_HOVER};
    border-color: {FG_ACCENT};
}}
QPushButton:disabled {{
    color: {FG_DIM};
    background-color: {BG_WIDGET};
    border-color: {BORDER_COLOR};
}}
QPushButton#btnStart {{
    background-color: {BUTTON_START};
    border-color: {FG_ACCENT};
    color: {FG_ACCENT};
    font-weight: 600;
}}
QPushButton#btnStart:hover {{
    background-color: {BUTTON_START_H};
}}
QPushButton#btnStop {{
    background-color: {BUTTON_STOP};
    border-color: {FG_YELLOW};
    color: {FG_YELLOW};
    font-weight: 600;
}}
QPushButton#btnStop:hover {{
    background-color: {BUTTON_STOP_H};
}}
QPushButton#btnApply {{
    background-color: {BUTTON_APPLY};
    border-color: {FG_GREEN};
    color: {FG_GREEN};
    font-weight: 600;
    min-width: 90px;
}}
QPushButton#btnApply:hover {{
    background-color: {BUTTON_APPLY_H};
}}
QPushButton#btnCancel {{
    background-color: {BUTTON_CANCEL};
    border-color: {FG_RED};
    color: {FG_RED};
    font-weight: 600;
    min-width: 90px;
}}
QPushButton#btnCancel:hover {{
    background-color: {BUTTON_CANCEL_H};
}}
QTableView {{
    background-color: {BG_TABLE};
    alternate-background-color: {BG_TABLE_ALT};
    gridline-color: {BORDER_COLOR};
    color: {FG_PRIMARY};
    border: 1px solid {BORDER_COLOR};
    border-radius: 4px;
    selection-background-color: {BG_SELECTED};
    selection-color: {FG_PRIMARY};
}}
QTableView::item {{
    padding: 4px 8px;
    border: none;
}}
QHeaderView::section {{
    background-color: {BG_HEADER};
    color: {FG_SECONDARY};
    font-weight: 600;
    font-size: {FONT_SIZE_SM}px;
    border: none;
    border-right: 1px solid {BORDER_COLOR};
    border-bottom: 1px solid {BORDER_COLOR};
    padding: 5px 8px;
}}
QHeaderView::section:last {{
    border-right: none;
}}
QStatusBar {{
    background-color: {STATUS_BAR_BG};
    color: {FG_SECONDARY};
    border-top: 1px solid {BORDER_COLOR};
    font-size: {FONT_SIZE_SM}px;
    padding: 2px 8px;
}}
QLabel {{
    color: {FG_PRIMARY};
}}
QLabel#selectedMirrorLabel {{
    color: {FG_ACCENT};
    font-size: {FONT_SIZE_SM}px;
}}
QTextEdit, QPlainTextEdit {{
    background-color: {BG_WIDGET};
    color: {FG_PRIMARY};
    border: 1px solid {BORDER_COLOR};
    border-radius: 4px;
    font-family: monospace;
    font-size: {FONT_SIZE_SM}px;
}}
QScrollBar:vertical {{
    background-color: {BG_WIDGET};
    width: 12px;
    margin: 0;
}}
QScrollBar::handle:vertical {{
    background-color: {BORDER_COLOR};
    border-radius: 6px;
    min-height: 20px;
    margin: 2px;
}}
QScrollBar::handle:vertical:hover {{
    background-color: {FG_DIM};
}}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0;
}}
QScrollBar:horizontal {{
    background-color: {BG_WIDGET};
    height: 12px;
    margin: 0;
}}
QScrollBar::handle:horizontal {{
    background-color: {BORDER_COLOR};
    border-radius: 6px;
    min-width: 20px;
    margin: 2px;
}}
QFrame#selectedMirrorBox {{
    background-color: {BG_WIDGET};
    border: 1px solid {BORDER_COLOR};
    border-radius: 5px;
    padding: 4px;
}}
QSplitter::handle {{
    background-color: {BORDER_COLOR};
}}
"""
