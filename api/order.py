import json
from http.server import BaseHTTPRequestHandler
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import parse_qs, urlsplit

from orders import ORDER_ID, fetch_order, seed_database


class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        query = parse_qs(urlsplit(self.path).query)
        broken = query.get("mode") == ["missing"]
        events = []
        with TemporaryDirectory() as folder:
            database = Path(folder) / "orders.db"
            seed_database(database)
            selected = database.with_name("missing.db") if broken else database
            status = fetch_order(selected, events.append)
        payload = json.dumps({"order": ORDER_ID, "status": status, "events": events}).encode()
        self.send_response(503 if status is None else 200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(payload)
