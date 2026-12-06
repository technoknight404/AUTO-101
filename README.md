# FixPilot AI · AUTO-101

Homingo Hack Days, Phase 1. Reproduce an order-service outage and capture the SQLite error that explains it.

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

Each browser session uses a temporary seeded database. Requests open the database read-only so a missing path reliably fails.

The recovery timer starts on the first failed fetch and stops on the next successful fetch. Repeated failures keep the original start time. The elapsed time includes the operator's actions. The downloadable log includes the selected database filenames and the verified recovery event.

## Optional model connectivity check

The demo runs offline. For a live generation check, configure your local environment with an OpenAI API key in `OPENAI_API_KEY` and an accessible model name in `OPENAI_MODEL`, then run `python check_model.py`. This makes one API request with a short test prompt. Keep credentials outside the repository.
