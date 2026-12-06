"""Exercise the production offline matcher locally. Run: python stress_phase2.py"""

import json
import argparse
from collections import Counter
from pathlib import Path

from diagnosis import diagnose


ROOT = Path(__file__).resolve().parent
UNKNOWN = "Insufficient evidence"
SUPPORTED = {"01": "Database open failure", "02": "Database lock contention",
             "08": "Storage capacity exhausted", "09": "DNS lookup failure",
             "11": "Upstream timeout"}
EXTRA = {
    "37": ("Negated hypothesis", UNKNOWN,
           "ERROR incident 42: upstream read timeout ruled out; cause still unknown"),
    "38": ("OS storage error without severity prefix", "Storage capacity exhausted",
           "OSError: [Errno 28] No space left on device"),
    "39": ("Dependency timeout, alternate wording", "Upstream timeout",
           "ERROR inventory did not respond before the caller's 3-second deadline"),
    "40": ("Contradictory independent incidents", UNKNOWN,
           "ERROR checkout database is locked\nERROR shipping resolver returned NXDOMAIN"),
}
CANARY = "SYNTHETIC_TEST_VALUE_784"


def cases():
    folder = ROOT / "public" / "samples"
    labels = json.loads((folder / "labels.json").read_text())
    for key in sorted(labels):
        lines = (folder / f"{key}.txt").read_text().splitlines()
        expected = UNKNOWN if key == "34" else SUPPORTED.get(key, labels[key])
        yield key, labels[key], expected, lines, 1
    for key, (name, expected, body) in EXTRA.items():
        yield key, name, expected, body.splitlines(), 0


def variants(lines, clue):
    yield "original", "\n".join(lines), clue + 1
    yield "CRLF and leading blank", "\r\n" + "\r\n".join(lines), clue + 2
    yield "reversed order", "\n".join(reversed(lines)), len(lines) - clue
    yield "uppercase", "\n".join(lines).upper(), clue + 1
    yield "JSON lines", "\n".join(json.dumps({"message": s}) for s in lines), clue + 1
    yield "credential noise", f"INFO password={CANARY}\n" + "\n".join(lines), clue + 2


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "qa" / "phase2-expanded-results.json")
    args = parser.parse_args()
    results = []
    for key, name, expected, lines, clue in cases():
        for variant, text, source_number in variants(lines, clue):
            row = dict(case=key, name=name, variant=variant, expected=expected, input=text)
            try:
                report = diagnose(text)
                citations = report["citations"]
                row.update(actual=report["cause"], diagnosis_ok=report["cause"] == expected,
                           citations=citations,
                           valid_line_numbers=all(1 <= n <= len(text.splitlines()) for n in citations),
                           source_line_cited=source_number in citations if expected != UNKNOWN else None,
                           redacted=CANARY not in json.dumps(report) if CANARY in text else None)
            except Exception as exc:
                row["exception"] = repr(exc)
            results.append(row)
    dest = args.output
    dest.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print("Cases/runs:", len({r["case"] for r in results}), len(results))
    print("Diagnosis matches:", sum(r.get("diagnosis_ok", False) for r in results))
    print("Mismatch counts:", Counter(r["case"] for r in results if not r.get("diagnosis_ok")))
    print("Exceptions:", sum("exception" in r for r in results))
    print("Bad citation indexes:", sum(r.get("valid_line_numbers") is False for r in results))
    print("Expected specific diagnosis with source cited:", Counter(r.get("source_line_cited") for r in results if r["expected"] != UNKNOWN))
    print("Canary checks:", Counter(r["redacted"] for r in results if r.get("redacted") is not None))
    print("Original inputs:", [(r["case"], r["expected"], r.get("actual")) for r in results if r["variant"] == "original" and not r.get("diagnosis_ok")])
    print("Saved:", dest)
    if any(not r.get("diagnosis_ok") or not r.get("valid_line_numbers")
           or r.get("source_line_cited") is False or r.get("redacted") is False for r in results):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
