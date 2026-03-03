"""
MirrorBench – Main Window
=========================
Linux Mint–inspired mirror speed tester.
Dark UI · Live MB/s · Real-time row re-ranking · Top-10 highlight.
"""
from __future__ import annotations

import threading
from typing import List, Optional

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QComboBox, QPushButton, QTableView, QStatusBar, QLabel,
    QFrame, QSizePolicy, QAbstractItemView, QHeaderView,
    QDialog, QTextEdit, QDialogButtonBox, QApplication,
    QSplitter,
)
from PyQt6.QtCore import (
    Qt, QTimer, pyqtSignal, QObject, pyqtSlot, QThread, QSize,
)
from PyQt6.QtGui import QFont, QCursor

from mirrorbench.core.models import MirrorEntry, MirrorStatus
from mirrorbench.core.runner import TestRunner
from mirrorbench.core.sorter import MirrorSorter
from mirrorbench.gui.table_model import MirrorTableModel
from mirrorbench.gui.clipboard import (
    copy_to_clipboard, show_copied_toast, build_snippet,
)
from mirrorbench.gui.theme import (
    STYLESHEET, FG_ACCENT, FG_SECONDARY, FG_DIM, BG_WIDGET, BORDER_COLOR,
    FG_PRIMARY, BG_WINDOW,
)
from mirrorbench import providers


# ── Worker bridge ───────────────────────────────────────────────────────────

class _Bridge(QObject):
    """
    Runs in the GUI thread; provides Qt signals that the TestRunner
    (which spawns real threads) emits to push UI updates safely.
    """
    speed_updated   = pyqtSignal(object, float)   # entry, mbps
    mirror_done     = pyqtSignal(object)           # entry
    all_done        = pyqtSignal()

    def on_speed(self, entry: MirrorEntry, mbps: float) -> None:
        self.speed_updated.emit(entry, mbps)

    def on_done(self, entry: MirrorEntry) -> None:
        self.mirror_done.emit(entry)

    def on_all_done(self) -> None:
        self.all_done.emit()


# ── Apply/snippet dialog ─────────────────────────────────────────────────────

class _SnippetDialog(QDialog):
    def __init__(self, snippet: str, distro: str, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"Config Snippet – {distro.capitalize()}")
        self.setMinimumSize(580, 320)
        layout = QVBoxLayout(self)
        layout.setSpacing(10)

        info = QLabel(
            "Copy and apply this snippet to configure your system mirror.\n"
            "MirrorBench does NOT modify system files automatically."
        )
        info.setStyleSheet(f"color: {FG_SECONDARY}; font-size: 12px;")
        info.setWordWrap(True)
        layout.addWidget(info)

        self.text_edit = QTextEdit()
        self.text_edit.setPlainText(snippet)
        self.text_edit.setReadOnly(True)
        self.text_edit.setFont(QFont("Monospace", 11))
        layout.addWidget(self.text_edit)

        btns = QDialogButtonBox()
        copy_btn = QPushButton("📋  Copy to Clipboard")
        close_btn = QPushButton("Close")
        btns.addButton(copy_btn, QDialogButtonBox.ButtonRole.ActionRole)
        btns.addButton(close_btn, QDialogButtonBox.ButtonRole.RejectRole)
        copy_btn.clicked.connect(lambda: (
            copy_to_clipboard(snippet),
            copy_btn.setText("✓  Copied!"),
        ))
        close_btn.clicked.connect(self.reject)
        layout.addWidget(btns)


# ── Main Window ──────────────────────────────────────────────────────────────

class MainWindow(QMainWindow):
    """
    Primary application window.
    Layout:
        ┌─ toolbar ───────────────────────────────────────────┐
        │  [Distro▾] [Release▾]  [▶ Start Test] [⏹ Stop]    │
        ├─ table ─────────────────────────────────────────────┤
        │  Country │ Mirror │ Speed                           │
        │  ...                                                │
        ├─ bottom bar ────────────────────────────────────────┤
        │  Selected mirror: <url>  [Apply] [Cancel]          │
        └─────────────────────────────────────────────────────┘
    Status bar at bottom.
    """

    def __init__(self):
        super().__init__()
        self.setWindowTitle("MirrorBench – Mirror Speed Tester")
        self.setMinimumSize(900, 580)
        self.resize(1100, 680)
        self.setStyleSheet(STYLESHEET)

        self._entries: List[MirrorEntry] = []
        self._runner = TestRunner(concurrency=20)
        self._sorter = MirrorSorter()
        self._bridge = _Bridge(self)
        self._selected_entry: Optional[MirrorEntry] = None
        self._testing = False
        self._done_count = 0
        self._total_count = 0
        self._load_generation: int = 0  # incremented each load; stale threads check this

        # Debounced resort timer
        self._resort_timer = QTimer(self)
        self._resort_timer.setInterval(400)   # ms
        self._resort_timer.timeout.connect(self._do_resort)
        self._resort_timer.setSingleShot(False)

        self._setup_ui()
        self._connect_signals()
        self._populate_provider_combo()
        self._on_provider_changed()   # load initial release list

    # ── UI construction ─────────────────────────────────────────────────────

    def _setup_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(10, 8, 10, 6)
        main_layout.setSpacing(8)

        # ── Toolbar ──
        toolbar = QHBoxLayout()
        toolbar.setSpacing(8)

        distro_label = QLabel("Distro:")
        distro_label.setStyleSheet(f"color: {FG_SECONDARY}; font-size: 12px;")
        toolbar.addWidget(distro_label)

        self.combo_distro = QComboBox()
        self.combo_distro.setMinimumWidth(175)
        toolbar.addWidget(self.combo_distro)

        release_label = QLabel("Release:")
        release_label.setStyleSheet(f"color: {FG_SECONDARY}; font-size: 12px;")
        toolbar.addWidget(release_label)

        self.combo_release = QComboBox()
        self.combo_release.setMinimumWidth(260)
        toolbar.addWidget(self.combo_release)

        toolbar.addSpacing(16)

        self.btn_start = QPushButton("▶  Start Test")
        self.btn_start.setObjectName("btnStart")
        self.btn_start.setMinimumWidth(120)
        toolbar.addWidget(self.btn_start)

        self.btn_stop = QPushButton("⏹  Stop")
        self.btn_stop.setObjectName("btnStop")
        self.btn_stop.setEnabled(False)
        self.btn_stop.setMinimumWidth(90)
        toolbar.addWidget(self.btn_stop)

        toolbar.addStretch()

        mirror_count_label = QLabel("Mirrors:")
        mirror_count_label.setStyleSheet(f"color: {FG_SECONDARY}; font-size: 12px;")
        toolbar.addWidget(mirror_count_label)

        self.lbl_mirror_count = QLabel("–")
        self.lbl_mirror_count.setStyleSheet(f"color: {FG_ACCENT}; font-size: 12px; font-weight: bold;")
        toolbar.addWidget(self.lbl_mirror_count)

        main_layout.addLayout(toolbar)

        # ── Table ──
        self.table_model = MirrorTableModel(self)
        self.table_view = QTableView()
        self.table_view.setModel(self.table_model)
        self.table_view.setAlternatingRowColors(True)
        self.table_view.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table_view.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table_view.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table_view.verticalHeader().setVisible(False)
        self.table_view.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.table_view.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.table_view.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        self.table_view.horizontalHeader().setMinimumSectionSize(80)
        self.table_view.setShowGrid(True)
        self.table_view.setWordWrap(False)
        self.table_view.setRowHeight(0, 28)
        self.table_view.verticalHeader().setDefaultSectionSize(28)
        self.table_view.setSortingEnabled(False)   # we handle sorting ourselves
        self.table_view.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))

        main_layout.addWidget(self.table_view, stretch=1)

        # ── Bottom bar ──
        bottom = QHBoxLayout()
        bottom.setSpacing(8)

        # Selected mirror box
        self.frame_selected = QFrame()
        self.frame_selected.setObjectName("selectedMirrorBox")
        self.frame_selected.setFrameShape(QFrame.Shape.StyledPanel)
        sel_layout = QHBoxLayout(self.frame_selected)
        sel_layout.setContentsMargins(8, 4, 8, 4)
        sel_layout.setSpacing(6)

        lbl_sel_title = QLabel("Selected:")
        lbl_sel_title.setStyleSheet(f"color: {FG_SECONDARY}; font-size: 12px; font-weight: 600;")
        sel_layout.addWidget(lbl_sel_title)

        self.lbl_selected_url = QLabel("—")
        self.lbl_selected_url.setObjectName("selectedMirrorLabel")
        self.lbl_selected_url.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        self.lbl_selected_url.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.lbl_selected_url.setStyleSheet(
            f"color: {FG_ACCENT}; font-size: 12px; text-decoration: underline;"
        )
        self.lbl_selected_url.setWordWrap(False)
        self.lbl_selected_url.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        sel_layout.addWidget(self.lbl_selected_url, stretch=1)

        bottom.addWidget(self.frame_selected, stretch=1)

        self.btn_apply = QPushButton("✓  Apply")
        self.btn_apply.setObjectName("btnApply")
        self.btn_apply.setEnabled(False)
        bottom.addWidget(self.btn_apply)

        self.btn_cancel = QPushButton("✕  Cancel")
        self.btn_cancel.setObjectName("btnCancel")
        bottom.addWidget(self.btn_cancel)

        main_layout.addLayout(bottom)

        # ── Status bar ──
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Ready — select a distro and click Start Test.")

    # ── Signal connections ──────────────────────────────────────────────────

    def _connect_signals(self):
        self.combo_distro.currentTextChanged.connect(self._on_provider_changed)
        self.btn_start.clicked.connect(self._on_start)
        self.btn_stop.clicked.connect(self._on_stop)
        self.btn_apply.clicked.connect(self._on_apply)
        self.btn_cancel.clicked.connect(self._on_cancel)
        self.table_view.clicked.connect(self._on_table_click)
        self.lbl_selected_url.mousePressEvent = self._on_url_label_click

        # Bridge → UI (all in GUI thread via queued connections)
        self._bridge.speed_updated.connect(self._on_speed_update)
        self._bridge.mirror_done.connect(self._on_mirror_done)
        self._bridge.all_done.connect(self._on_all_done)

    # ── Provider / Release combos ───────────────────────────────────────────

    def _populate_provider_combo(self):
        provider_names = {
            "ubuntu":    "Ubuntu",
            "debian":    "Debian",
            "mint":      "Linux Mint",
            "arch":      "Arch Linux",
            "manjaro":   "Manjaro",
            "fedora":    "Fedora",
            "opensuse":  "openSUSE",
            "centos":    "CentOS Stream",
            "rocky":     "Rocky Linux",
            "almalinux": "AlmaLinux",
            "kali":      "Kali Linux",
            "alpine":    "Alpine Linux",
            "voidlinux": "Void Linux",
            "pardus":    "Pardus",
        }
        self.combo_distro.blockSignals(True)
        self.combo_distro.clear()
        for key, label in provider_names.items():
            self.combo_distro.addItem(label, userData=key)
        self.combo_distro.blockSignals(False)

    def _on_provider_changed(self):
        key = self.combo_distro.currentData() or "ubuntu"
        try:
            prov = providers.get_provider(key)
        except Exception:
            return
        releases       = getattr(prov, "RELEASES", [])
        default        = getattr(prov, "DEFAULT_RELEASE", "")
        release_labels = getattr(prov, "RELEASE_LABELS", {})
        self.combo_release.blockSignals(True)
        self.combo_release.clear()
        if releases:
            for r in releases:
                label = release_labels.get(r, r)
                self.combo_release.addItem(label, userData=r)
            idx = self.combo_release.findData(default)
            if idx >= 0:
                self.combo_release.setCurrentIndex(idx)
            self.combo_release.setEnabled(True)
        else:
            self.combo_release.addItem("(rolling)", userData="")
            self.combo_release.setEnabled(False)
        self.combo_release.blockSignals(False)

        # Pre-load mirrors silently
        self._load_mirrors()

    def _load_mirrors(self):
        """Fetch mirror list in a background thread; then populate table."""
        self._load_generation += 1
        gen = self._load_generation          # capture now; checked in callback

        key         = self.combo_distro.currentData() or "ubuntu"
        release     = self.combo_release.currentData() or ""
        rel_display = self.combo_release.currentText()
        if rel_display == "(rolling)":
            rel_display = ""

        self.status_bar.showMessage("Fetching mirror list…")
        self.btn_start.setEnabled(False)

        def _fetch():
            try:
                prov = providers.get_provider(key)
                entries = prov.fetch_mirrors(release)
            except Exception:
                entries = []
            return entries

        def _done(entries):
            if gen != self._load_generation:
                return   # stale – user changed distro before this finished; discard
            self._entries = entries
            self.table_model.set_entries(entries)
            self.lbl_mirror_count.setText(str(len(entries)))
            self.btn_start.setEnabled(True)
            rel_str = f" {rel_display}" if rel_display else ""
            self.status_bar.showMessage(
                f"Loaded {len(entries)} mirrors for {key.capitalize()}{rel_str}."
                "  Click ▶ Start Test to begin."
            )

        t = threading.Thread(target=lambda: _done(_fetch()), daemon=True)
        t.start()

    # ── Test lifecycle ──────────────────────────────────────────────────────

    def _on_start(self):
        if not self._entries:
            self.status_bar.showMessage("No mirrors loaded. Select a distro first.")
            return

        key     = self.combo_distro.currentData() or "ubuntu"
        release = self.combo_release.currentData() or ""

        try:
            prov = providers.get_provider(key)
            if hasattr(prov, "get_test_path"):
                test_path = prov.get_test_path(release)
            else:
                test_path = getattr(prov, "TEST_PATH", "").format(release=release)
        except Exception:
            test_path = ""

        # Reset all entries
        for e in self._entries:
            e.status  = MirrorStatus.PENDING
            e.speed_mbps   = None
            e.instant_mbps = None
            e.latency_ms   = None
            e.error_msg    = ""
            e.samples      = []

        self._done_count  = 0
        self._total_count = len(self._entries)
        self._testing     = True
        self.table_model.set_testing(True)
        self.table_model.set_entries(self._entries)
        self.btn_start.setEnabled(False)
        self.btn_stop.setEnabled(True)
        self.combo_distro.setEnabled(False)
        self.combo_release.setEnabled(False)
        self._resort_timer.start()

        self.status_bar.showMessage(
            f"Testing 0/{self._total_count} mirrors…  (concurrency=20)"
        )

        self._runner.start(
            entries=self._entries,
            test_path=test_path,
            on_speed=self._bridge.on_speed,
            on_done=self._bridge.on_done,
            on_all_done=self._bridge.on_all_done,
        )

    def _on_stop(self):
        self._runner.stop()
        self._resort_timer.stop()
        self._testing = False
        self.btn_stop.setEnabled(False)
        self.btn_start.setEnabled(True)
        self.combo_distro.setEnabled(True)
        key = self.combo_distro.currentData() or "ubuntu"
        try:
            prov = providers.get_provider(key)
            if getattr(prov, "RELEASES", []):
                self.combo_release.setEnabled(True)
        except Exception:
            pass
        self.status_bar.showMessage(
            f"Stopped.  {self._done_count}/{self._total_count} mirrors tested."
        )
        self._finalise()

    # ── Live update handlers ─────────────────────────────────────────────────

    @pyqtSlot(object, float)
    def _on_speed_update(self, entry: MirrorEntry, mbps: float) -> None:
        """Called ~every 350 ms per mirror while downloading."""
        self.table_model.notify_row_changed(entry)
        # Resort is handled by the timer

    @pyqtSlot(object)
    def _on_mirror_done(self, entry: MirrorEntry) -> None:
        self._done_count += 1
        self.table_model.notify_row_changed(entry)
        self.status_bar.showMessage(
            f"Testing {self._done_count}/{self._total_count} mirrors…"
        )

    @pyqtSlot()
    def _on_all_done(self) -> None:
        self._resort_timer.stop()
        self._testing = False
        self._do_resort()   # Final sort
        self._finalise()

        self.btn_stop.setEnabled(False)
        self.btn_start.setEnabled(True)
        self.combo_distro.setEnabled(True)
        key = self.combo_distro.currentData() or "ubuntu"
        try:
            prov = providers.get_provider(key)
            if getattr(prov, "RELEASES", []):
                self.combo_release.setEnabled(True)
        except Exception:
            pass

        done  = sum(1 for e in self._entries if e.status == MirrorStatus.DONE)
        error = sum(1 for e in self._entries if e.status == MirrorStatus.ERROR)
        self.status_bar.showMessage(
            f"Done — {done} mirrors measured, {error} errors.  "
            "Top 10 highlighted in green."
        )

    def _finalise(self):
        """Sort and highlight top 10."""
        from mirrorbench.core.sorter import MirrorSorter
        sorted_entries = MirrorSorter.sort(self._entries)
        self._entries = sorted_entries
        self.table_model.update_entries(sorted_entries)
        self.table_model.mark_top10()

    # ── Debounced resort timer ───────────────────────────────────────────────

    def _do_resort(self):
        if not self._entries:
            return
        from mirrorbench.core.sorter import MirrorSorter
        sorted_entries = MirrorSorter.sort(self._entries)
        # Only update model if order actually changed
        old_urls = [e.url for e in self._entries]
        new_urls = [e.url for e in sorted_entries]
        if old_urls != new_urls:
            self._entries = sorted_entries
            self.table_model.update_entries(sorted_entries)

    # ── Table / URL click ───────────────────────────────────────────────────

    def _on_table_click(self, index):
        entry = self.table_model.entry_at(index.row())
        if entry:
            self._set_selected(entry)
            # Click on mirror column → copy URL
            from mirrorbench.gui.table_model import COL_MIRROR
            if index.column() == COL_MIRROR:
                copy_to_clipboard(entry.url)
                show_copied_toast(self.status_bar, f"✓ Copied: {entry.url}")

    def _on_url_label_click(self, event):
        if self._selected_entry:
            copy_to_clipboard(self._selected_entry.url)
            show_copied_toast(self.status_bar)

    def _set_selected(self, entry: MirrorEntry):
        self._selected_entry = entry
        url = entry.url
        # Truncate for display
        display = url if len(url) < 80 else url[:77] + "…"
        self.lbl_selected_url.setText(display)
        self.lbl_selected_url.setToolTip(url)
        self.btn_apply.setEnabled(True)

    # ── Apply / Cancel ──────────────────────────────────────────────────────

    def _on_apply(self):
        if not self._selected_entry:
            return
        release = self.combo_release.currentData() or ""
        snippet = build_snippet(self._selected_entry, release)
        dlg = _SnippetDialog(
            snippet,
            self._selected_entry.distro,
            parent=self,
        )
        dlg.exec()

    def _on_cancel(self):
        self._selected_entry = None
        self.lbl_selected_url.setText("—")
        self.btn_apply.setEnabled(False)
        # Clear table selection
        self.table_view.clearSelection()

    def closeEvent(self, event):
        """Stop the runner cleanly before Qt shuts down (prevents daemon-thread stderr crash)."""
        self._resort_timer.stop()
        self._runner.stop()
        event.accept()
