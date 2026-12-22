"""Serve exactly one generated HTML report on loopback; useful over SSH tunnels."""
from __future__ import annotations

import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import stat
import os
import sys

MAX_BYTES = 200 * 1024 * 1024


def read_report(path: Path) -> bytes:
    if path.suffix.lower() not in (".html", ".htm"):
        raise ValueError("Select a generated HTML report")
    # Refuse non-regular input. Read the one explicitly chosen file, once.
    if not stat.S_ISREG(path.stat().st_mode):
        raise ValueError("Report must be a regular file")
    fd = os.open(path, os.O_RDONLY | getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_BINARY", 0))
    with os.fdopen(fd, "rb") as f:
        info = os.fstat(f.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_size > MAX_BYTES:
            raise ValueError("Report must be a regular file under 200 MiB")
        data = f.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES or b'id="inventory-data"' not in data or b'id="explorer-runtime"' not in data:
        raise ValueError("Expected a bounded ShowMyRig report")
    return data


def make_server(report: bytes, port: int = 8765) -> ThreadingHTTPServer:
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *_args):
            # Do not log paths, remote-provided headers or file contents.
            pass

        def respond(self, code, body=b"", content_type="text/plain; charset=utf-8", head=False):
            self.send_response(code)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("X-Frame-Options", "DENY")
            self.send_header("Content-Security-Policy",
                             "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data:; connect-src 'none'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'")
            self.end_headers()
            if not head:
                self.wfile.write(body)

        def fetch(self, head=False):
            # Host allowlist mitigates browser DNS rebinding: no arbitrary Host
            # or public interface. Loopback is not an authentication mechanism.
            actual_port = self.server.server_address[1]
            if self.headers.get("Host", "").lower() not in {f"127.0.0.1:{actual_port}", f"localhost:{actual_port}"}:
                self.respond(403, b"Forbidden", head=head)
            elif self.path != "/":
                self.respond(404, b"Not found", head=head)
            else:
                self.respond(200, report, "text/html; charset=utf-8", head)

        def do_GET(self):
            self.fetch()

        def do_HEAD(self):
            self.fetch(True)

        def do_POST(self):
            self.respond(405, b"Method not allowed")

    return ThreadingHTTPServer(("127.0.0.1", port), Handler)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("report", type=Path, help="The generated private or shared HTML")
    p.add_argument("--port", type=int, default=8765, help="Loopback port (default 8765)")
    args = p.parse_args(argv)
    if not 1024 <= args.port <= 65535:
        p.error("Choose a non-privileged TCP port (1024-65535)")
    try:
        report = read_report(args.report)
        with make_server(report, args.port) as server:
            print(f"Open http://127.0.0.1:{args.port}/ in your browser. Loopback only. Ctrl+C to stop.", flush=True)
            server.serve_forever()
    except KeyboardInterrupt:
        return 0
    except (OSError, ValueError):
        print("Unable to serve the selected report; check its format, permissions, and port.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
