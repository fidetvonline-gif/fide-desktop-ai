from __future__ import annotations
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

STATIC = Path(__file__).parent / "static"

def make_server(jarvis):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *a):  # quiet
            pass

        def _send(self, code, body, ctype="application/json"):
            data = body if isinstance(body, bytes) else json.dumps(body).encode()
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            if self.path in ("/", "/index.html"):
                self._send(200, (STATIC / "index.html").read_bytes(), "text/html; charset=utf-8")
            elif self.path == "/api/status":
                self._send(200, jarvis.status())
            else:
                self._send(404, {"error": "not found"})

        def do_POST(self):
            try:
                length = int(self.headers.get("Content-Length", 0))
                payload = json.loads(self.rfile.read(length) or b"{}")
            except Exception:
                return self._send(400, {"error": "bad json"})
            if self.path == "/api/chat":
                self._send(200, jarvis.handle(payload.get("text", ""),
                                              confirmed=bool(payload.get("confirm"))))
            elif self.path == "/api/kill":
                jarvis.safety.engage_kill_switch()
                self._send(200, {"reply": "Kill switch engaged.", "state": "idle"})
            else:
                self._send(404, {"error": "not found"})
    return ThreadingHTTPServer((jarvis.cfg.host, jarvis.cfg.port), Handler)

def serve(jarvis):
    srv = make_server(jarvis)
    print(f"[Jarvis] Core online at http://{jarvis.cfg.host}:{jarvis.cfg.port}  (Ctrl+C to stop)")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\n[Jarvis] Shutting down.")
