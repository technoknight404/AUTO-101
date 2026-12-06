# FixPilot AI

Homingo Hackathon submission for **B3 — The AI On-Call Engineer**.

FixPilot helps an on-call engineer investigate a failed request and verify recovery. Try the live order service, open one of 36 synthetic incidents, or upload a sanitised UTF-8 log.

**[Open the demo](https://fixpilot-auto-101.vercel.app)** · [Watch the 65-second walkthrough](https://fixpilot-auto-101.vercel.app/submission/demo.mp4) · [Download the six-slide pitch](https://fixpilot-auto-101.vercel.app/submission/FixPilot.pptx) · [Read the submission summary](https://fixpilot-auto-101.vercel.app/submission/summary.txt)

## Reproduce the outage

1. Fetch order ORD-1042, then select **Use missing database path** and fetch again.
2. Select **Analyze log**. Expand the cited line to see the SQLite error.
3. Restore the database path, then select **Verify recovery**. The service repeats the lookup and records the elapsed time.

## How it works

The public site uses a Python function to perform the SQLite lookup. A separate endpoint matches redacted log lines against 33 troubleshooting guides. Each report shows the observed symptom, evidence, next action and a recovery check. A generic 500 response produces a request for more evidence. Hosted model review is optional and requires a configured gateway key. The judged demo works without one.

## Evidence and setup

- [API acceptance results](qa/final-200.json) — 50 simulated clients submitted 200 logs across 80 scenarios to a local instance of the production handler. All 200 met the expected diagnosis, citation and redaction checks.
- [Regression results](qa/phase2-expanded-results.json) — 40 synthetic cases replayed six ways, including changed line numbers, repeated errors and credential masking.
- [20-parameter demo review and limitations](qa/REVIEW.md)
- [Setup, benchmarks and implementation notes](docs/development.md)

Run `python final_acceptance.py` from the repo root to exercise the local HTTP endpoint with 50 simulated users. Historical benchmark data is in `qa/`.
