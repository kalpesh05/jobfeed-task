"""Minimal HTTP server exposing GET /jobs using Python's standard library."""
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from jobfeed.feed import load, search

DEFAULT_DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "jobs.json"


def _parse_bool(value, default=True):
    if value is None:
        return default
    v = value.strip().lower()
    if v in {"false", "0", "no", "off"}:
        return False
    if v in {"true", "1", "yes", "on"}:
        return True
    return default


def make_handler(jobs):
    class JobFeedHandler(BaseHTTPRequestHandler):
        def _send_json(self, status, payload):
            body = json.dumps(payload).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            parsed = urlparse(self.path)
            if parsed.path != "/jobs":
                self._send_json(404, {"error": "Not found"})
                return

            params = parse_qs(parsed.query)
            city = params.get("city", [None])[0]
            q = params.get("q", [None])[0]
            fresher_only = _parse_bool(params.get("fresher_only", [None])[0], default=True)

            results = search(jobs, city=city, role_contains=q, fresher_only=fresher_only)
            self._send_json(200, results)

        def log_message(self, format, *args):
            # Silence default stderr request logging during tests.
            pass

    return JobFeedHandler


def create_server(host="127.0.0.1", port=8000, data_path=DEFAULT_DATA_PATH):
    jobs = load(str(data_path))
    return ThreadingHTTPServer((host, port), make_handler(jobs))


def main():
    host = os.environ.get("HOST", "0.0.0.0")
    port = int(os.environ.get("PORT", "8000"))
    server = create_server(host=host, port=port)
    print(f"Serving job feed on http://{host}:{port}/jobs")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
