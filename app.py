import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        ready = os.getenv("READY", "yes") == "yes"
        code = {"/": 200, "/live": 200, "/ready": 200 if ready else 503}.get(self.path, 404)
        body = json.dumps({"version": os.getenv("VERSION", "v1"), "status": code}).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", 8080), Handler).serve_forever()
