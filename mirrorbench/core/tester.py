"""
Mirror speed tester.

Measures:
  1) TCP connect latency (socket connect, no ICMP)
  2) Throughput via HTTP Range download of a small metadata file,
     streaming and sampling every ~300ms → MB/s rolling average.

Emits Qt signals for live UI updates.
"""
from __future__ import annotations

import socket
import time
import threading
from typing import Optional
from urllib.parse import urlparse
import ssl
import urllib.request
import urllib.error

from PyQt6.QtCore import QObject, pyqtSignal

from mirrorbench.core.models import MirrorEntry, MirrorStatus

# ── constants ──────────────────────────────────────────────────────────────
CONNECT_TIMEOUT   = 5.0    # seconds for TCP connect probe
HTTP_TIMEOUT      = 12.0   # seconds total for speed test request
RANGE_BYTES       = 524_288  # 512 KB range request for speed test
SAMPLE_INTERVAL   = 0.35   # seconds between speed samples (UI update trigger)
MAX_CONCURRENCY   = 20     # semaphore limit
CHUNK_SIZE        = 16_384  # 16 KB read chunks

_SSL_CTX = ssl.create_default_context()


def _tcp_latency(host: str, port: int, timeout: float = CONNECT_TIMEOUT) -> Optional[float]:
    """Return TCP connect time in milliseconds, or None on failure."""
    try:
        t0 = time.perf_counter()
        with socket.create_connection((host, port), timeout=timeout):
            pass
        return (time.perf_counter() - t0) * 1000.0
    except OSError:
        return None


def _port_for_scheme(scheme: str) -> int:
    return 443 if scheme == "https" else 80


class MirrorTester(QObject):
    """
    Tests a single MirrorEntry.
    Emits signals so the GUI can update live.
    Thread-safe: each instance runs in a worker thread.
    """

    # signals
    speed_updated  = pyqtSignal(object, float)   # (entry, instant_mbps)
    test_finished  = pyqtSignal(object)           # (entry,)

    def __init__(self, entry: MirrorEntry, test_path: str,
                 stop_event: threading.Event,
                 parent: Optional[QObject] = None):
        super().__init__(parent)
        self.entry = entry
        self.test_path = test_path
        self.stop_event = stop_event

    def run(self) -> None:
        entry = self.entry
        if self.stop_event.is_set():
            entry.status = MirrorStatus.SKIPPED
            self.test_finished.emit(entry)
            return

        entry.status = MirrorStatus.TESTING
        entry.samples.clear()
        entry.speed_mbps = None
        entry.instant_mbps = None
        entry.latency_ms = None
        entry.error_msg = ""

        try:
            parsed = urlparse(entry.url)
            if parsed.scheme not in ("http", "https") or not parsed.hostname:
                raise ValueError("Expected an HTTP or HTTPS mirror URL")
            port = parsed.port or _port_for_scheme(parsed.scheme)
            entry.latency_ms = _tcp_latency(parsed.hostname, port)
            if not self.stop_event.is_set():
                test_url = entry.url.rstrip("/") + "/" + self.test_path.lstrip("/")
                self._measure_speed(test_url)
        except urllib.error.HTTPError as exc:
            entry.status = MirrorStatus.ERROR
            entry.error_msg = f"HTTP {exc.code}"
        except urllib.error.URLError as exc:
            reason = str(exc.reason)
            entry.status = MirrorStatus.ERROR
            if "SSL" in reason or "CERT" in reason or "certificate" in reason.lower():
                entry.error_msg = "SSL cert error"
            else:
                entry.error_msg = reason[:55]
        except Exception as exc:
            entry.status = MirrorStatus.ERROR
            entry.error_msg = str(exc)[:55]

        if self.stop_event.is_set():
            entry.status = MirrorStatus.SKIPPED
            entry.speed_mbps = None
            entry.instant_mbps = None
            entry.error_msg = ""
        elif entry.status == MirrorStatus.TESTING:
            if entry.speed_mbps is not None and entry.speed_mbps > 0:
                entry.status = MirrorStatus.DONE
            else:
                entry.status = MirrorStatus.ERROR
                if not entry.error_msg:
                    entry.error_msg = "No data received"

        self.test_finished.emit(entry)

    def _measure_speed(self, url: str) -> None:
        entry = self.entry
        req = urllib.request.Request(url)
        req.add_header("Range", f"bytes=0-{RANGE_BYTES - 1}")
        req.add_header("User-Agent", "MirrorBench/1.1 (mirror speed tester)")
        req.add_header("Accept-Encoding", "identity")

        with urllib.request.urlopen(req, timeout=HTTP_TIMEOUT, context=_SSL_CTX) as resp:
            t_start = time.perf_counter()
            t_last_sample = t_start
            bytes_in_window = 0
            total_bytes = 0

            while not self.stop_event.is_set():
                chunk = resp.read(min(CHUNK_SIZE, RANGE_BYTES - total_bytes))
                if not chunk:
                    break

                n = len(chunk)
                total_bytes += n
                bytes_in_window += n
                now = time.perf_counter()
                elapsed_window = now - t_last_sample

                if elapsed_window >= SAMPLE_INTERVAL:
                    instant = (bytes_in_window / elapsed_window) / (1024 * 1024)
                    entry.add_speed_sample(instant)
                    self.speed_updated.emit(entry, instant)
                    bytes_in_window = 0
                    t_last_sample = now

                if total_bytes >= RANGE_BYTES:
                    break

            total_elapsed = time.perf_counter() - t_start
            if total_elapsed > 0 and total_bytes > 0 and not self.stop_event.is_set():
                overall = (total_bytes / total_elapsed) / (1024 * 1024)
                entry.add_speed_sample(overall)
                entry.speed_mbps = overall
                self.speed_updated.emit(entry, overall)
