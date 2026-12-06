# FixPilot developer guide

Run commands from the repository root. The hosted demo, video and pitch deck are linked from the [project overview](../README.md).

## Phase 2 incident diagnosis

The report groups matching redacted error messages across timestamps and demo sequence numbers. Expand a group to inspect its message, count, and original source indices. Different service names and metric values remain distinct. Optional hosted review prioritises cited lines and their neighbouring context within its 80-line budget, including evidence late in a file.

Choose the order-service timeline, a library sample or a UTF-8 log file, then select **Analyze log**. Expand a citation to inspect its redacted source line. For a live outage, restore the database path and select **Verify recovery** to issue a fresh order lookup on the public demo.

The default engine uses 33 runbooks, text signatures and numeric capacity checks. It can also identify a successful lookup or a successful retry. Weak or conflicting evidence triggers a request for more context. Common credential patterns are masked; use sanitized logs. Uploaded files are sent to the FixPilot analysis endpoint for the request. Optional hosted review sends a limited redacted excerpt to Vercel AI Gateway when requested and configured with a server-side `AI_GATEWAY_API_KEY`.

Run `python -m unittest test_demo test_diagnosis` in the Streamlit environment to check the demo journey, planned incidents, input limits, redaction, and ambiguous logs.

### Phase 2 acceptance results

Run `python stress_phase2.py` for 40 synthetic cases in six formats and orderings. The original run had 18 mismatches. Compare the [original observations](../qa/phase2-stress-results.json) with the [first corrected run](../qa/phase2-current-results.json).

The expanded suite expects 222 specific diagnoses or observed outcomes and 18 abstentions. The [expanded results](../qa/phase2-expanded-results.json) record every case. These synthetic fixtures measure regression behaviour.

[Open the live demo](https://fixpilot-auto-101.vercel.app). The hosted version runs the same SQLite lookup in a Vercel Function. Each request gets a fresh fixture, and the browser keeps the incident timeline until reset.

## Run locally

From this repository in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python -m streamlit run app.py
```

## Demo

1. Select **Fetch order**. Order ORD-1042 should be ready to ship.
2. Select **Use missing database path**, then **Fetch order** again. The service reports an outage. The numbered log records SQLite failing to open the configured file.
3. Select **Restore database path**, then **Fetch order**. The same order succeeds. Download the log to retain the incident.
4. **Reset demo** restores the healthy configuration and clears the on-screen history.

The local Streamlit session uses a temporary seeded database. Requests open the database read-only so a missing path reliably fails.

The recovery timer starts on the first failed fetch and stops on the next successful fetch. Repeated failures keep the original start time. The elapsed time includes the operator's actions. The downloadable log includes the selected database filenames and the verified recovery event.

## Phase 1 verification

Both interfaces use the same [36 synthetic logs](../public/samples/). To reproduce the experimental local model benchmark after installing the optional dependencies below, run `python stress_logs.py --rounds 4 --output rerun.json`. The [recorded model run](../qa/sample-results.json) scored 33/144 when answer positions rotated. The public demo uses the runbook matcher.

On December 6, 2026, the production browser check fetched ORD-1042, triggered the SQLite open error, restored the path, fetched the same order again, downloaded the numbered recovery log, and reset the demo. The local UI regression test passes with `python -m unittest test_demo`.

The local inference probe runs a pinned SmolLM2-135M-Instruct model on CPU. It asks a factual question and checks that the model generates the expected city name. The first run downloads about 140 MB into the user model cache. Run these commands in an environment with the optional model dependencies:

```powershell
python -m pip install numpy onnxruntime huggingface_hub tokenizers
python check_local_model.py
```

## Optional hosted model check

Run `python check_model.py` with either Vercel AI Gateway credentials (`VERCEL_OIDC_TOKEN` or `AI_GATEWAY_API_KEY`) or direct OpenAI credentials (`OPENAI_API_KEY` and `OPENAI_MODEL`). It checks that the reply matches a fresh challenge. Gateway model selection can be overridden with `AI_GATEWAY_MODEL`. Keep credentials outside the repository. The public Phase 1 demo operates independently of either hosted model provider.
