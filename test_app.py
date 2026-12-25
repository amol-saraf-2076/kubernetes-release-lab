from http.client import HTTPConnection
import os
import threading
import unittest
from unittest.mock import patch
from app import Handler, ThreadingHTTPServer


class ProbeTest(unittest.TestCase):
    def setUp(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        self.client = HTTPConnection(*server.server_address, timeout=3)
        self.addCleanup(self.client.close)

    def status(self, path):
        self.client.request("GET", path)
        response = self.client.getresponse()
        response.read()
        return response.status

    @patch.dict(os.environ, READY="no")
    def test_failed_release(self):
        self.assertEqual(self.status("/ready"), 503)
        self.assertEqual(self.status("/live"), 200)

    def test_normal(self):
        self.assertEqual(self.status("/ready"), 200)
        self.assertEqual(self.status("/"), 200)
        self.assertEqual(self.status("/missing"), 404)
