"""
Sorting logic with debounce support.

Keeps a stable sort: when speeds are equal, preserve previous order.
"""
from __future__ import annotations

import time
from typing import List

from mirrorbench.core.models import MirrorEntry, MirrorStatus


RESORT_INTERVAL = 0.4   # seconds between re-sorts (debounce)


class MirrorSorter:
    """Manages debounced, stable re-sorting of a mirror list."""

    def __init__(self) -> None:
        self._last_sort: float = 0.0

    def should_resort(self) -> bool:
        now = time.monotonic()
        if now - self._last_sort >= RESORT_INTERVAL:
            self._last_sort = now
            return True
        return False

    @staticmethod
    def sort(entries: List[MirrorEntry]) -> List[MirrorEntry]:
        """
        Sort mirrors: DONE/TESTING by speed descending, then PENDING, then ERROR/SKIPPED.
        Stable sort preserves relative order for equal keys.
        """
        def priority(e: MirrorEntry) -> tuple:
            if e.status in (MirrorStatus.DONE, MirrorStatus.TESTING):
                return (0, -e.sort_key)
            if e.status == MirrorStatus.PENDING:
                return (1, 0.0)
            return (2, 0.0)   # ERROR / SKIPPED

        return sorted(entries, key=priority)
