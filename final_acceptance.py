"""Run 50 synthetic clients, four requests each, on loopback HTTP."""
import json
import threading
from concurrent.futures import ThreadPoolExecutor
from http.server import ThreadingHTTPServer
from time import perf_counter
from urllib.request import Request, urlopen

from api.diagnose import handler
from stress_phase2 import cases, UNKNOWN, ROOT

EXAMPLES = [
    ("storage: ENOSPC writing snapshot", "Storage capacity exhausted"),
    ("ERROR connection refused by inventory", "Connection refused"),
    ("WARN cache peer certificate has expired", "Expired TLS certificate"),
    ("Too many requests from importer", "Rate limiting"),
    ("503 service entering maintenance", "Upstream maintenance"),
    ("crawler: too many redirects", "Redirect loop"),
    ("ERROR request entity too large", "Payload too large"),
    ("ERROR expired credential for worker", "Expired credential"),
    ("ERROR missing required configuration for worker", "Missing configuration"),
    ("ERROR invalid configuration type in consumer", "Invalid configuration type"),
    ("EACCES opening report", "File permission denied"),
    ("TemplateNotFound: invoice.html", "Missing template"),
    ("JSONDecodeError in message", "Invalid JSON"),
    ("UnicodeDecodeError decoding row", "Unsupported encoding"),
    ("WARN time drift exceeded at node 9", "Clock skew"),
    ("worker OOMKilled", "Memory limit reached"),
    ("EMFILE opening socket", "File descriptor exhaustion"),
    ("ERROR enqueue_rate=50/s consume_rate=2/s oldest_age=3m", "Queue backlog"),
    ("ERROR busy_threads=7 max_threads=7 pending=9", "Thread pool saturation"),
    ("EADDRINUSE bind at localhost", "Port already in use"),
    ("WARN incompatible dependency version for renderer", "Dependency version conflict"),
    ("WARN message expired after retention", "Message too old"),
    ("WARN cache eviction pressure during imports", "Cache eviction pressure"),
    ("ERROR allocation consumed 18/18 GiB", "Quota exhausted"),
    ("ERROR pool in_use=4 max=4 waiting=1", "Database pool exhaustion"),
    ("ERROR undefined column in invoice query", "Schema version mismatch"),
    ("ERROR read only transaction", "Read-only database"),
    ("ERROR duplicate key on shipment", "Duplicate key"),
    ("ERROR chosen as deadlock victim", "Transaction deadlock"),
    ("ERROR cannot open sqlite database path", "Database open failure"),
    ("ERROR write transaction waiting for database lock", "Database lock contention"),
    ("ERROR dns hostname resolution failed", "DNS lookup failure"),
    ("WARN worker failed to reply within 12 seconds", "Upstream timeout"),
    ("INFO orders lookup result=ok id=ORD-QA", "Healthy request"),
    ("WARN connection dropped; retry succeeded id=741", "Transient failure recovered"),
    ("ERROR generic failure at checkout", UNKNOWN),
    ("WARN upstream read timeout excluded", UNKNOWN),
    ("ERROR pool in_use=2 max=6 waiting=0", UNKNOWN),
    ("ERROR busy_threads=1 max_threads=3 pending=0", UNKNOWN),
    ("WARN enqueue_rate=4/s consume_rate=8/s oldest_age=0m", UNKNOWN),
]


class QuietHandler(handler):
    def log_message(self, *args):
        pass


class LoadTestServer(ThreadingHTTPServer):
    request_queue_size = 100


def main():
    catalog = [(expected, "\n".join(lines), clue + 1) for _, _, expected, lines, clue in cases()]
    catalog.extend((expected, text, 1) for text, expected in EXAMPLES)
    assert len(catalog) == 80
    start_wave = threading.Barrier(50, timeout=30)
    with LoadTestServer(("127.0.0.1", 0), QuietHandler) as server:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        def client(user):
            rows = []
            start_wave.wait()
            for step in range(4):
                sequence = 4 * user + step
                case = sequence % len(catalog)
                expected, log, clue = catalog[case]
                marker = f"TEST_{user}_{step}"
                lines = f"INFO client={user} password={marker}\n" + log
                start = perf_counter()
                req = Request(f"http://127.0.0.1:{server.server_port}/api/diagnose", data=lines.encode())
                with urlopen(req, timeout=15) as response:
                    report = json.load(response)
                ok = (report["cause"] == expected and marker not in json.dumps(report) and
                      (expected == UNKNOWN or clue + 1 in report["citations"]))
                rows.append(dict(user=user+1, scenario=case+1, expected=expected, actual=report["cause"],
                                 passed=ok, ms=round((perf_counter()-start)*1000, 2)))
            return rows
        try:
            with ThreadPoolExecutor(max_workers=50) as pool:
                rows = [row for batch in pool.map(client, range(50)) for row in batch]
        finally:
            server.shutdown()
            thread.join()
    target = ROOT / "qa" / "final-200.json"
    target.parent.mkdir(exist_ok=True)
    target.write_text(json.dumps(rows, indent=2), encoding="utf-8")
    failures = [row for row in rows if not row["passed"]]
    print("passed", len(rows)-len(failures), "of", len(rows), "scenarios",len(set(r["scenario"] for r in rows)),
          "loopback p95 ms", sorted(r["ms"] for r in rows)[189], "failures", failures[:5])
    return bool(failures)


if __name__ == "__main__":
    raise SystemExit(main())
