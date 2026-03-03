"""
Qt table model for the mirror list.

Columns: Flag+Country | Mirror URL | Speed
Supports:
- Live data updates via Qt data model
- Top-10 green highlight after test completion
- Per-row background color based on status
- Stable sort (preserves relative order on equal keys)
"""
from __future__ import annotations

from typing import Any, List, Optional
import math

from PyQt6.QtCore import (
    QAbstractTableModel, QModelIndex, Qt, QVariant, pyqtSignal,
)
from PyQt6.QtGui import QColor, QFont, QBrush

from mirrorbench.core.models import MirrorEntry, MirrorStatus
from mirrorbench.gui.theme import (
    BG_TOP10, BG_TESTING, BG_ERROR, BG_TABLE, BG_TABLE_ALT, BG_SELECTED,
    FG_PRIMARY, FG_DIM, FG_GREEN, FG_YELLOW, FG_RED, FG_SPEED,
)

COL_COUNTRY = 0
COL_MIRROR  = 1
COL_SPEED   = 2
COLUMNS     = ["Country", "Mirror", "Speed"]


class MirrorTableModel(QAbstractTableModel):
    """
    Model holding a sorted list of MirrorEntry objects.
    The view connects to this; all data changes go through
    beginResetModel / endResetModel or dataChanged signals.
    """

    mirrorSelected = pyqtSignal(object)    # emits MirrorEntry on click

    def __init__(self, parent=None):
        super().__init__(parent)
        self._entries: List[MirrorEntry] = []
        self._top10_urls: set[str] = set()
        self._testing_in_progress: bool = False

    # ── public API ──────────────────────────────────────────────────────────

    def set_entries(self, entries: List[MirrorEntry]) -> None:
        self.beginResetModel()
        self._entries = list(entries)
        self._top10_urls.clear()
        self._testing_in_progress = False
        self.endResetModel()

    def update_entries(self, entries: List[MirrorEntry]) -> None:
        """Replace with a re-sorted list while minimising flicker."""
        self.beginResetModel()
        self._entries = list(entries)
        self.endResetModel()

    def notify_row_changed(self, entry: MirrorEntry) -> None:
        """Emit dataChanged for a single row (by URL lookup)."""
        for i, e in enumerate(self._entries):
            if e is entry:
                idx_l = self.index(i, 0)
                idx_r = self.index(i, len(COLUMNS) - 1)
                self.dataChanged.emit(idx_l, idx_r, [Qt.ItemDataRole.DisplayRole,
                                                      Qt.ItemDataRole.BackgroundRole,
                                                      Qt.ItemDataRole.ForegroundRole])
                break

    def mark_top10(self) -> None:
        """Highlight the top 10 by speed after testing finishes."""
        done = [e for e in self._entries if e.speed_mbps is not None]
        done.sort(key=lambda e: e.speed_mbps or 0, reverse=True)
        self._top10_urls = {e.url for e in done[:10]}
        self._testing_in_progress = False
        # refresh all rows
        if self._entries:
            self.dataChanged.emit(
                self.index(0, 0),
                self.index(len(self._entries) - 1, len(COLUMNS) - 1),
                [Qt.ItemDataRole.BackgroundRole],
            )

    def set_testing(self, value: bool) -> None:
        self._testing_in_progress = value

    def entry_at(self, row: int) -> Optional[MirrorEntry]:
        if 0 <= row < len(self._entries):
            return self._entries[row]
        return None

    # ── QAbstractTableModel interface ───────────────────────────────────────

    def rowCount(self, parent: QModelIndex = QModelIndex()) -> int:
        return len(self._entries)

    def columnCount(self, parent: QModelIndex = QModelIndex()) -> int:
        return len(COLUMNS)

    def headerData(self, section: int, orientation: Qt.Orientation,
                   role: int = Qt.ItemDataRole.DisplayRole) -> Any:
        if orientation == Qt.Orientation.Horizontal:
            if role == Qt.ItemDataRole.DisplayRole:
                return COLUMNS[section]
            if role == Qt.ItemDataRole.TextAlignmentRole:
                return Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
        return QVariant()

    def data(self, index: QModelIndex,
             role: int = Qt.ItemDataRole.DisplayRole) -> Any:
        if not index.isValid():
            return QVariant()

        row = index.row()
        col = index.column()
        if row >= len(self._entries):
            return QVariant()
        entry = self._entries[row]

        if role == Qt.ItemDataRole.DisplayRole:
            return self._display(entry, col)

        if role == Qt.ItemDataRole.BackgroundRole:
            return self._background(entry, row)

        if role == Qt.ItemDataRole.ForegroundRole:
            return self._foreground(entry, col)

        if role == Qt.ItemDataRole.TextAlignmentRole:
            if col == COL_SPEED:
                return Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
            return Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter

        if role == Qt.ItemDataRole.UserRole:
            return entry    # for retrieval on click

        return QVariant()

    # ── helpers ─────────────────────────────────────────────────────────────

    def _display(self, entry: MirrorEntry, col: int) -> str:
        if col == COL_COUNTRY:
            flag = entry.flag_emoji
            country = entry.country or "--"
            return f"{flag}  {country}"
        if col == COL_MIRROR:
            return entry.url
        if col == COL_SPEED:
            return entry.display_speed
        return ""

    def _background(self, entry: MirrorEntry, row: int) -> QBrush:
        if entry.url in self._top10_urls:
            return QBrush(QColor(BG_TOP10))
        if entry.status == MirrorStatus.TESTING:
            return QBrush(QColor(BG_TESTING))
        if entry.status == MirrorStatus.ERROR:
            return QBrush(QColor(BG_ERROR))
        alt = QColor(BG_TABLE_ALT) if row % 2 else QColor(BG_TABLE)
        return QBrush(alt)

    def _foreground(self, entry: MirrorEntry, col: int) -> QBrush:
        if col == COL_SPEED:
            if entry.status == MirrorStatus.DONE:
                return QBrush(QColor(FG_SPEED))
            if entry.status == MirrorStatus.TESTING:
                return QBrush(QColor(FG_YELLOW))
            if entry.status == MirrorStatus.ERROR:
                return QBrush(QColor(FG_RED))
        if entry.status == MirrorStatus.ERROR:
            return QBrush(QColor(FG_RED))
        if entry.status == MirrorStatus.PENDING:
            return QBrush(QColor(FG_DIM))
        return QBrush(QColor(FG_PRIMARY))
