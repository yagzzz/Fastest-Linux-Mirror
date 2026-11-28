"""Run mirror tests in a bounded thread pool."""
from __future__ import annotations

import threading
from concurrent.futures import CancelledError, ThreadPoolExecutor
from typing import Callable

from PyQt6.QtCore import Qt

from mirrorbench.core.models import MirrorEntry, MirrorStatus
from mirrorbench.core.tester import MAX_CONCURRENCY, MirrorTester


class TestRunner:
    def __init__(self, concurrency: int = MAX_CONCURRENCY) -> None:
        self.concurrency = concurrency
        self._stop_event = threading.Event()
        self._executor: ThreadPoolExecutor | None = None

    def start(
        self,
        entries: list[MirrorEntry],
        test_path: str,
        on_speed: Callable,
        on_done: Callable,
        on_all_done: Callable,
    ) -> None:
        stop_event = threading.Event()
        executor = ThreadPoolExecutor(max_workers=self.concurrency)
        self._stop_event = stop_event
        self._executor = executor
        futures = {}
        testers = []

        for entry in entries:
            tester = MirrorTester(entry, test_path, stop_event)
            tester.speed_updated.connect(on_speed, Qt.ConnectionType.DirectConnection)
            tester.test_finished.connect(on_done, Qt.ConnectionType.DirectConnection)
            testers.append(tester)
            futures[executor.submit(tester.run)] = entry

        def finish():
            try:
                for future, entry in futures.items():
                    try:
                        future.result()
                    except CancelledError:
                        entry.status = MirrorStatus.SKIPPED
                        on_done(entry)
                    except Exception as exc:
                        entry.status = MirrorStatus.ERROR
                        entry.error_msg = str(exc)[:55]
                        on_done(entry)
                on_all_done()
            except RuntimeError:
                pass
            finally:
                executor.shutdown()
                testers.clear()

        threading.Thread(target=finish, daemon=True, name="mirrorbench-watcher").start()

    def stop(self) -> None:
        self._stop_event.set()
        if self._executor:
            self._executor.shutdown(wait=False, cancel_futures=True)
