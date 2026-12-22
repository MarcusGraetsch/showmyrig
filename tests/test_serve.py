import http.client
from pathlib import Path
import tempfile
import threading
import unittest

from showmyrig.serve import read_report, make_server


class ServeTests(unittest.TestCase):
    def test_explicit_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "report.html"
            path.write_bytes(b'<!doctype html><script id="inventory-data"></script><script id="explorer-runtime"></script>')
            self.assertEqual(read_report(path), path.read_bytes())
            with self.assertRaises(ValueError):
                read_report(Path(tmp) / "inventory.json")
            path.write_bytes(b"<html>not a report</html>")
            with self.assertRaises(ValueError):
                read_report(path)

    def test_loopback_only_and_no_directory_serving(self):
        content = b"<html>selected report</html>"
        server = make_server(content, 0)
        self.assertEqual("127.0.0.1", server.server_address[0])
        port = server.server_address[1]
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            def request(method, path, host=None):
                conn = http.client.HTTPConnection("127.0.0.1", port, timeout=3)
                conn.request(method, path, headers={"Host": host or f"127.0.0.1:{port}"})
                res = conn.getresponse()
                response = (res.status, res.read(), res.getheader("Cache-Control"), res.getheader("Content-Security-Policy"))
                conn.close()
                return response
            status, body, cache, csp = request("GET", "/")
            self.assertEqual((status, body, cache), (200, content, "no-store"))
            self.assertIn("frame-ancestors 'none'", csp)
            self.assertEqual(request("HEAD","/")[1], b"")
            self.assertEqual(request("GET","/inventar.json")[0],404)
            self.assertEqual(request("GET","/../private.json")[0],404)
            self.assertEqual(request("GET","/?anything")[0],404)
            self.assertEqual(request("GET","/",f"attacker.example:{port}")[0],403)
            self.assertEqual(request("POST","/")[0],405)
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=3)
