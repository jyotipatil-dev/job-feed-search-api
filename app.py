"""Job Feed Search API and webpage server."""

import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import urlparse, parse_qs

from jobfeed.feed import load, search

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "data" / "jobs.json"
HTML_FILE = BASE_DIR / "index.html"


class JobAPIHandler(BaseHTTPRequestHandler):

    def send_json(self, status, data):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parsed = urlparse(self.path)

        # Serve the website
        if parsed.path in ("/", "/index.html"):
            try:
                html = HTML_FILE.read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(html)))
                self.end_headers()
                self.wfile.write(html)
            except OSError:
                self.send_json(500, {"error": "Could not find index.html"})
            return

        # Serve the job search API
        if parsed.path != "/jobs":
            self.send_json(404, {"error": "Endpoint not found"})
            return

        params = parse_qs(parsed.query)
        city = params.get("city", [None])[0]
        role = params.get("role", [None])[0]
        fresher_param = params.get("fresher_only", ["true"])[0]
        fresher_only = fresher_param.lower() != "false"

        try:
            jobs = load(str(DATA_FILE))
            results = search(
                jobs,
                city=city,
                role_contains=role,
                fresher_only=fresher_only
            )
            self.send_json(200, {
                "count": len(results),
                "jobs": results
            })
        except (OSError, json.JSONDecodeError) as error:
            self.send_json(500, {"error": str(error)})

    def log_message(self, format, *args):
        print("[API]", format % args)


if __name__ == "__main__":
    server = HTTPServer(("127.0.0.1", 8000), JobAPIHandler)

    print("Job Feed server running!")
    print("Website: http://127.0.0.1:8000/")
    print("API: http://127.0.0.1:8000/jobs")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
    finally:
        server.server_close()