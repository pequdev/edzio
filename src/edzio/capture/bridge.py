# src/edzio/capture/bridge.py: a localhost bridge for Chrome captures (BRO-202, saves tokens). It serves
# the in-page extractor modules from src/edzio/capture/js/ and writes what they post to
# tmp/out/research/<study>/chrome/, so page data goes to disk instead of through the conversation.
# Start from the repo root (background): uv run edzio bridge
# In the page (Claude in Chrome javascript_tool), one short line with the token the bridge prints at start:
#   (await import('http://127.0.0.1:8765/m/run.mjs?v=1')).run('euro', 'page', {token: '<token>'})
# Writes need that per-run token and an Origin from the study's sites (study.yaml), so another page open in the
# browser cannot overwrite capture files.
from __future__ import annotations

import json
import re
import secrets
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

from edzio.evidence.envelope import now
from edzio.paths import INPAGE, OUT
from edzio.util import origin, slug

PORT = 8765
NAME = re.compile(r"^[a-z0-9-]{1,40}$")
TOKEN = secrets.token_urlsafe(18)
ALLOWED: set[str] = set()   # origins of the study's sites, filled by serve()


def origins_from_study(study: str) -> set[str]:
    from edzio.run import load
    return {origin(s["url"]) for s in load(study)["sites"]}



class Handler(BaseHTTPRequestHandler):
    def _cors(self):
        caller = self.headers.get("Origin", "")
        if caller in ALLOWED:
            self.send_header("Access-Control-Allow-Origin", caller)
            self.send_header("Vary", "Origin")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "content-type")
        self.send_header("Access-Control-Allow-Private-Network", "true")

    def log_message(self, fmt, *args):   # one quiet line per request
        print(f"{now()} {self.command} {self.path.split('?')[0]}", flush=True)

    def do_OPTIONS(self):
        self.send_response(204)
        self._cors()
        self.end_headers()

    def do_GET(self):
        path = urlsplit(self.path).path
        if path == "/ping":
            return self._send(200, "text/plain", b"ok")
        m = re.match(r"^/m/([a-z0-9-]+\.mjs)$", path)
        if not m or not (INPAGE / m.group(1)).exists():
            return self._send(404, "text/plain", b"not found")
        return self._send(200, "text/javascript", (INPAGE / m.group(1)).read_bytes())

    def do_POST(self):
        parts = urlsplit(self.path)
        m = re.match(r"^/save/([a-z0-9-]+)/([a-z0-9-]+)$", parts.path)
        if not m or not NAME.match(m.group(1)) or not NAME.match(m.group(2)):
            return self._send(400, "application/json", b'{"error":"bad path"}')
        study, task = m.groups()
        if self.headers.get("Origin", "") not in ALLOWED:
            return self._send(403, "application/json", b'{"error":"origin not allowed"}')
        if not secrets.compare_digest(parse_qs(parts.query).get("t", [""])[0], TOKEN):
            return self._send(403, "application/json", b'{"error":"bad token"}')
        body = self.rfile.read(min(int(self.headers.get("Content-Length", 0)), 20_000_000))
        try:
            data = json.loads(body)
        except json.JSONDecodeError:
            return self._send(400, "application/json", b'{"error":"bad json"}')
        url = parse_qs(parts.query).get("url", [data.get("url", "unknown")])[0]
        folder = OUT / study / "chrome" / task
        folder.mkdir(parents=True, exist_ok=True)
        out = folder / f"{slug(url)}.json"
        data.setdefault("saved_at", now())
        data.setdefault("via", "claude-in-chrome, owner's Chrome, one page view")
        out.write_text(json.dumps(data, indent=1, ensure_ascii=False))
        summary = data.get("summary") or {}
        return self._send(200, "application/json",
                          json.dumps({"saved": str(out.relative_to(OUT)), "bytes": len(body), **summary},
                                     ensure_ascii=False).encode())

    def _send(self, code, ctype, payload: bytes):
        self.send_response(code)
        self._cors()
        self.send_header("Content-Type", ctype + "; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)


def serve(port: int = PORT, study: str = "euro"):
    ALLOWED.update(origins_from_study(study))
    print(f"bridge on http://127.0.0.1:{port} serving {INPAGE}; token {TOKEN}; origins {len(ALLOWED)}", flush=True)
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
