# سيرفر فيسبر: بيقدّم الملفات زي python -m http.server + بيفتح المواقع بنفسه (/api/open)
# عشان الأوامر تشتغل حتى لو إنت على برنامج تاني.
import http.server, socketserver, json, webbrowser, os
from urllib.parse import urlparse

PORT = 8000
os.chdir(os.path.dirname(os.path.abspath(__file__)))

class Handler(http.server.SimpleHTTPRequestHandler):
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map, ".webmanifest": "application/manifest+json", ".js": "text/javascript"}

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def _reply(self, code, obj):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        local = self.client_address[0] in ("127.0.0.1", "::1", "::ffff:127.0.0.1")
        host = (self.headers.get("Host") or "").split(":")[0]
        origin = self.headers.get("Origin") or ""
        origin_ok = (not origin) or urlparse(origin).hostname in ("localhost", "127.0.0.1")
        if self.path != "/api/open" or not (local and origin_ok and host in ("localhost", "127.0.0.1")):
            return self._reply(403, {"ok": False})
        try:
            n = min(int(self.headers.get("Content-Length") or 0), 4096)
            url = str(json.loads(self.rfile.read(n) or b"{}").get("url", ""))
            p = urlparse(url)
            if p.scheme not in ("http", "https") or not p.netloc:
                raise ValueError("bad url")
            webbrowser.open(url)
            self._reply(200, {"ok": True})
        except Exception:
            self._reply(400, {"ok": False})

    def log_message(self, *a):
        pass

class Server(socketserver.ThreadingMixIn, http.server.HTTPServer):
    allow_reuse_address = True
    daemon_threads = True

Server(("", PORT), Handler).serve_forever()
