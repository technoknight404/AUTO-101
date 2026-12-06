import json
import os
from http.server import BaseHTTPRequestHandler

from diagnosis import LIMIT, diagnose, model_review


class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_json(200, {"hostedReview": bool(os.getenv("AI_GATEWAY_API_KEY"))})

    def do_POST(self):
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= LIMIT:
                raise ValueError("Choose a nonempty log of at most 96 KiB.")
            result = diagnose(self.rfile.read(size).decode("utf-8-sig"))
            if self.headers.get("X-Model-Review") == "yes":
                model_review(result)
            status = 200
        except ValueError as exc:
            result = {"error": str(exc)}
            status = 400
        self.send_json(status, result)

    def send_json(self, status, result):
        data = json.dumps(result).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)
