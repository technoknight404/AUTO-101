# FixPilot AI · AUTO-101

Homingo Hack Days, Phase 1. Reproduce an order-service outage and capture the SQLite error that explains it.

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
