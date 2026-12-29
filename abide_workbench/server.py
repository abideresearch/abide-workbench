"""
Local Private Theological Research Workbench HTTP Server (`python -m abide_workbench.server`).
Zero external web framework dependencies; binds strictly to localhost (`127.0.0.1:8787`).
"""

from __future__ import annotations

import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from .config import load_config
from .hallucination_audit import BENCHMARK_CASES
from .morphology import fetch_passage
from .search import search_local_fts, search_logos_catalog

STATIC_DIR = Path(__file__).resolve().parent / "static"


def make_handler(cfg: dict):
    class WorkbenchHandler(BaseHTTPRequestHandler):
        def _send_json(self, payload: dict, status: int = 200) -> None:
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def _send_file(self, path: Path, ctype: str) -> None:
            data = path.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def log_message(self, fmt: str, *args) -> None:
            # Quiet clean stdout logging
            return

        def end_headers(self):
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("Content-Security-Policy", "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
            super().end_headers()

        def _local(self):
            host = self.headers.get("Host", "")
            port = self.server.server_port
            allowed = (f"127.0.0.1:{port}", f"localhost:{port}")
            return (host in allowed and self.headers.get("Origin", "http://" + host) == "http://" + host
                    and self.headers.get("Sec-Fetch-Site", "none") in ("same-origin", "none"))

        def do_GET(self) -> None:
            if not self._local():
                return self.send_error(403)
            try:
                return self._get()
            except (ValueError, TypeError, KeyError):
                return self._send_json({"error": "Invalid request"}, 400)

        def _get(self) -> None:
            parsed = urlparse(self.path)
            qs = parse_qs(parsed.query)

            if parsed.path in ("/", "/index.html"):
                return self._send_file(STATIC_DIR / "index.html", "text/html; charset=utf-8")

            if parsed.path == "/api/status":
                fts = search_local_fts(cfg, "Romans", limit=1)
                logos = search_logos_catalog(cfg, "Romans", limit=1)
                return self._send_json({
                    "ok": True,
                    "config_source": cfg.get("_loaded_from", "defaults"),
                    "registered_files": fts.get("registered_files", 0),
                    "local_books": fts.get("total_books", 0),
                    "local_chunks": fts.get("total_chunks", 0),
                    "logos_volumes": logos.get("total_volumes", 0),
                    "llm_provider": cfg.get("llm_audit", {}).get("provider", "xai"),
                    "llm_model": cfg.get("llm_audit", {}).get("model", "grok-4"),
                    "benchmark_cases": len(BENCHMARK_CASES),
                })

            if parsed.path == "/api/passage":
                book = qs.get("book", ["Rom"])[0]
                ch = int(qs.get("chapter", ["1"])[0])
                v1 = int(qs.get("v_start", ["1"])[0])
                v2 = int(qs.get("v_end", ["7"])[0])
                if not (1 <= ch <= 150 and 1 <= v1 <= v2 <= 176):
                    return self._send_json({"error":"Invalid verse range"},400)
                return self._send_json(fetch_passage(cfg, book, ch, v1, v2))

            if parsed.path == "/api/search":
                q = qs.get("q", [""])[0].strip()
                cat = qs.get("cat", [""])[0].strip()
                limit = min(100, max(1, int(qs.get("limit", ["12"])[0])))
                if not q:
                    return self._send_json({"results": []})
                return self._send_json(search_local_fts(cfg, q, cat, limit))

            if parsed.path == "/api/logos":
                q = qs.get("q", [""])[0].strip()
                limit = min(100, max(1, int(qs.get("limit", ["25"])[0])))
                if not q:
                    return self._send_json({"results": []})
                return self._send_json(search_logos_catalog(cfg, q, limit))

            if parsed.path == "/api/audit-rubric":
                return self._send_json({"cases": BENCHMARK_CASES})

            self.send_error(404, "Not found")

    return WorkbenchHandler


def main() -> None:
    ap = argparse.ArgumentParser(description="Start Abide Local Theological Research Workbench")
    ap.add_argument("--host", default=None)
    ap.add_argument("--port", type=int, default=None)
    ap.add_argument("--config", default=None)
    args = ap.parse_args()

    cfg = load_config(args.config)
    host = args.host or cfg.get("server_host", "127.0.0.1")
    port = args.port or int(cfg.get("server_port", 8787))

    if host not in ("127.0.0.1", "localhost"):
        raise SystemExit("Loopback only")
    server = ThreadingHTTPServer((host, port), make_handler(cfg))
    print(f"Abide Workbench running at http://{host}:{port}  (Press Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
