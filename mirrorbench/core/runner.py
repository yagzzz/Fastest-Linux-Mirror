"""
Concurrency manager: semaphore + thread pool for mirror tests.
"""
from __future__ import annotations

import threading
from concurrent.futures import ThreadPoolExecutor, Future
from typing import Callable, List

from mirrorbench.core.models import MirrorEntry
from mirrorbench.core.tester import MirrorTester, MAX_CONCURRENCY


class TestRunner:
    """
    Runs MirrorTester instances concurrently in a thread pool.
    Emits per-entry callbacks via Qt signals wired externally.
    """

    def __init__(self, concurrency: int = MAX_CONCURRENCY) -> None:
        self.concurrency = concurrency
        self._stop_event = threading.Event()
        self._executor: ThreadPoolExecutor | None = None
        self._futures: List[Future] = []

    def start(self,
              entries: List[MirrorEntry],
              test_path: str,
              on_speed: Callable,
              on_done: Callable,
              on_all_done: Callable) -> None:
        """
        entries    : list of MirrorEntry to test
        test_path  : provider-specific relative URL for speed probe
        on_speed   : callable(entry, instant_mbps)
        on_done    : callable(entry)
        on_all_done: callable()
        """
        self._stop_event.clear()
        self._futures.clear()
        self._executor = ThreadPoolExecutor(max_workers=self.concurrency)

        for entry in entries:
            if self._stop_event.is_set():
                break
            tester = MirrorTester(entry, test_path, self._stop_event)
            # Wire Qt signals on the tester; since we're connecting from outside
            # we pass lambda callbacks
            tester.speed_updated.connect(lambda e, sp: on_speed(e, sp))
            tester.test_finished.connect(lambda e: on_done(e))
            future = self._executor.submit(tester.run)
            self._futures.append(future)

        # Wait for all in a daemon thread so the UI is not blocked
        def _wait_all():
            try:
                for f in list(self._futures):
                    try:
                        f.result(timeout=90)
                    except Exception:
                        pass
                try:
                    on_all_done()
                except RuntimeError:
                    pass   # Qt app already shutting down
            except Exception:
                pass   # silently swallow shutdown-time errors

        watcher = threading.Thread(target=_wait_all, daemon=True, name="mirrorbench-watcher")
        watcher.start()

    def stop(self) -> None:
        self._stop_event.set()
        if self._executor:
            self._executor.shutdown(wait=False, cancel_futures=True)
