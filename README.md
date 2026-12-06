# FixPilot AI · AUTO-101

Homingo Hack Days, Phase 1. Reproduce an order-service outage and capture the SQLite error that explains it.

## Phase 2 incident diagnosis

Choose the order-service timeline, a library sample or a UTF-8 log file, then select **Analyze log**. Expand a citation to inspect its redacted source line. For a live outage, restore the database path and select **Verify recovery** to issue a fresh order lookup on the public demo.

The default engine matches individual error lines to five runbooks using weighted word overlap and exact phrases. It requests more evidence when matches are weak or competing. Common credential patterns are masked; use sanitized logs. Uploaded files are sent to the FixPilot analysis endpoint for the request. Optional hosted review sends a limited redacted excerpt to Vercel AI Gateway only when requested and configured with a server-side `AI_GATEWAY_API_KEY`. The app labels the fallback if review is unavailable. A valid line number and matching quote are necessary to display a model-selected runbook; a matching quote alone cannot prove causality.

Run `python -m unittest test_demo test_diagnosis` in the Streamlit environment to check the demo journey, planned incidents, input limits, redaction, and ambiguous logs.

### Phase 2 acceptance results

Run `python stress_phase2.py` for 40 synthetic cases in six formats and orderings. The original run had 18 mismatches. The corrected matcher recognizes storage errors without a severity prefix, detects missed-response deadlines, and separates a ruled-out hypothesis from independent evidence. The before/after observations are in `phase2-stress-results.json` and `phase2-current-results.json`.

The regression suite expects 42 specific diagnoses with the right source line and 198 abstentions. All 240 matched those expectations; all 40 synthetic credential checks passed. These are development fixtures for five runbooks. They measure regression behavior, not accuracy on unseen production incidents.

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

Both interfaces provide the same 36 synthetic logs from `public/samples/`. Each sample is independent of the live order-service timeline. To reproduce the local model benchmark after installing the optional model dependencies below, run `python stress_logs.py --rounds 4 --output rerun.json`. The four-choice benchmark rotates answer positions. The recorded run in `sample-results.json` scored 33/144; its predictions are unsuitable for automatic incident diagnosis.

On December 6, 2026, the production browser check fetched ORD-1042, triggered the SQLite open error, restored the path, fetched the same order again, downloaded the numbered recovery log, and reset the demo. The local UI regression test passes with `python -m unittest test_demo`.

The local inference probe runs a pinned SmolLM2-135M-Instruct model on CPU. It asks a factual question and checks that the model generates the expected city name. The first run downloads about 140 MB into the user model cache. Run these commands in an environment with the optional model dependencies:

```powershell
python -m pip install numpy onnxruntime huggingface_hub tokenizers
python check_local_model.py
```

## Optional hosted model check

Run `python check_model.py` with either Vercel AI Gateway credentials (`VERCEL_OIDC_TOKEN` or `AI_GATEWAY_API_KEY`) or direct OpenAI credentials (`OPENAI_API_KEY` and `OPENAI_MODEL`). It checks that the reply matches a fresh challenge. Gateway model selection can be overridden with `AI_GATEWAY_MODEL`. Keep credentials outside the repository. The public Phase 1 demo operates independently of either hosted model provider.
