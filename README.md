# FixPilot AI

FixPilot helps an on-call engineer investigate a failed request and verify recovery. Try the live order service, open a sample, or upload a sanitised UTF-8 log.

**[Live demo](https://fixpilot-auto-101.vercel.app) · [Narrated video](https://fixpilot-auto-101.vercel.app/submission/demo.mp4) · [Six-slide pitch](https://fixpilot-auto-101.vercel.app/submission/FixPilot.pptx)**

## Reproduce the outage

1. Fetch order ORD-1042, then select **Use missing database path** and fetch again.
2. Select **Analyze log**. Expand the cited line to see the SQLite error.
3. Restore the database path, then select **Verify recovery**. The service repeats the lookup and records the elapsed time.

## How it works

The public site uses a Python function to perform the SQLite lookup. A separate endpoint matches redacted log lines against 33 troubleshooting guides. Each report shows the observed symptom, evidence, next action and a recovery check. A generic 500 response produces a request for more evidence. Hosted model review is optional and requires a configured gateway key. The judged demo works without one.

## Evidence and setup

- [Final acceptance run and 20-parameter review](qa/REVIEW.md)
- [200 individual test outcomes](qa/final-200.json)
- [Setup, benchmarks and implementation notes](docs/development.md)
- [Submission summary](public/submission/summary.txt)

Run `python final_acceptance.py` from the repo root to exercise the local HTTP endpoint with 50 simulated users. Historical benchmark data is in `qa/`.
