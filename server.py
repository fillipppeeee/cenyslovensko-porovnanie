#!/usr/bin/env python3
"""Lokálny server pre skúšačku API cenyslovensko.sk.

Podáva porovnanie.html (/), skúšačku API tester.html (/tester) a všetko pod /api/ preposiela na https://api.cenyslovensko.sk
(API neposiela CORS hlavičky, takže z prehliadača sa priamo volať nedá).

Spustenie:  python3 server.py   ->  http://localhost:8787  (skúšačka: /tester)
"""
import os
import sys
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

UPSTREAM = "https://api.cenyslovensko.sk"
PORT = int(os.environ.get("PORT", sys.argv[1] if len(sys.argv) > 1 else 8787))
ROOT = os.path.dirname(os.path.abspath(__file__))


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def _send(self, status, body, ctype):
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _proxy(self, method):
        data = None
        if method == "POST":
            data = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        req = urllib.request.Request(UPSTREAM + self.path, data=data, method=method)
        req.add_header("User-Agent", "Mozilla/5.0 (cenyslovensko-api-tester)")
        req.add_header("Accept", "application/json")
        if data is not None:
            req.add_header("Content-Type", "application/json")
        try:
            with urllib.request.urlopen(req, timeout=90) as r:
                self._send(r.status, r.read(), r.headers.get("Content-Type", "application/json"))
        except urllib.error.HTTPError as e:
            self._send(e.code, e.read(), e.headers.get("Content-Type", "text/plain"))
        except Exception as e:  # sieť, timeout…
            self._send(502, ('{"proxyError": "%s"}' % str(e).replace('"', "'")).encode(), "application/json")

    def do_GET(self):
        if self.path.startswith("/api/"):
            return self._proxy("GET")
        pages = {"/": "porovnanie.html", "/index.html": "porovnanie.html", "/porovnanie": "porovnanie.html", "/porovnanie.html": "porovnanie.html", "/tester": "tester.html", "/tester.html": "tester.html"}
        page = pages.get(self.path.split("?")[0])
        if page:
            with open(os.path.join(ROOT, page), "rb") as f:
                return self._send(200, f.read(), "text/html; charset=utf-8")
        self._send(404, b"Not found", "text/plain")

    def do_POST(self):
        if self.path.startswith("/api/"):
            return self._proxy("POST")
        self._send(404, b"Not found", "text/plain")

    def log_message(self, fmt, *args):
        sys.stderr.write("%s %s\n" % (self.command, self.path))


if __name__ == "__main__":
    try:
        server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    except OSError:
        sys.exit(f"Port {PORT} je obsadený – skúšačka už asi beží na http://localhost:{PORT}\n"
                 f"Iný port: python3 server.py 8788")
    print(f"Porovnanie beží na http://localhost:{PORT}, skúšačka API na http://localhost:{PORT}/tester  (Ctrl+C ukončí)")
    server.serve_forever()
