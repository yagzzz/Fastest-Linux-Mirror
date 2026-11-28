import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from unittest.mock import patch

from mirrorbench.core.models import MirrorEntry, MirrorStatus
from mirrorbench.core.runner import TestRunner
from mirrorbench.core.tester import RANGE_BYTES, MirrorTester, _SSL_CTX


class MirrorProbeTests(unittest.TestCase):
    def test_benchmark_accepts_a_mirror_without_range_support(self):
        requests = []

        class MirrorHandler(BaseHTTPRequestHandler):
            def do_GET(self):
                requests.append((self.path, self.headers["Range"]))
                self.send_response(200)
                self.end_headers()
                try:
                    self.wfile.write(b"x" * (RANGE_BYTES * 2))
                except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
                    pass

            def log_message(self, *args):
                pass

        with ThreadingHTTPServer(("127.0.0.1", 0), MirrorHandler) as httpd:
            thread = threading.Thread(target=httpd.serve_forever, daemon=True)
            thread.start()
            try:
                entry = MirrorEntry(f"http://127.0.0.1:{httpd.server_port}/mirror/")
                MirrorTester(entry, "metadata", threading.Event()).run()
            finally:
                httpd.shutdown()
                thread.join()

        self.assertEqual(requests, [("/mirror/metadata", f"bytes=0-{RANGE_BYTES - 1}")])
        self.assertEqual(entry.status, MirrorStatus.DONE)
        self.assertGreater(entry.speed_mbps, 0)
        self.assertTrue(_SSL_CTX.check_hostname)

    def test_invalid_port_is_reported(self):
        entry = MirrorEntry("https://example.com:broken/")
        MirrorTester(entry, "metadata", threading.Event()).run()
        self.assertEqual(entry.status, MirrorStatus.ERROR)

    def test_stop_marks_work_in_flight_and_queued_entries(self):
        running, release, finished = (threading.Event() for _ in range(3))
        entries = [MirrorEntry("http://localhost/") for _ in range(3)]
        reported = []
        runner = TestRunner(concurrency=1)

        def wait_for_stop(*_):
            running.set()
            release.wait(5)

        with patch("mirrorbench.core.tester._tcp_latency", side_effect=wait_for_stop):
            runner.start(entries, "metadata", lambda *_: None, reported.append, finished.set)
            try:
                self.assertTrue(running.wait(2))
                runner.stop()
            finally:
                release.set()
            self.assertTrue(finished.wait(5))

        self.assertCountEqual([id(entry) for entry in reported], [id(entry) for entry in entries])
        self.assertTrue(all(entry.status == MirrorStatus.SKIPPED for entry in entries))
