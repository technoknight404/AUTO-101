from datetime import datetime, timezone
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic

import streamlit as st

from orders import ORDER_ID, fetch_order, seed_database


st.set_page_config(page_title="FixPilot AI", page_icon="🛠️")
state = st.session_state
if "workspace" not in state:
    state.workspace = TemporaryDirectory(prefix="fixpilot-")
    seed_database(Path(state.workspace.name) / "orders.db")
    state.events = []
    state.broken = False
    state.result = ""

state.setdefault("failed_at", None)
state.setdefault("recovery_seconds", None)


def log(message):
    now = datetime.now(timezone.utc).strftime("%H:%M:%S")
    state.events.append(f"{len(state.events) + 1:03d}  {now}Z  {message}")


st.title("FixPilot AI")
st.subheader("Order service")
st.caption(f"Demo order · {ORDER_ID}")
if st.button("Restore database path" if state.broken else "Use missing database path"):
    state.broken = not state.broken
    state.result = ""
    target = "missing.db" if state.broken else "orders.db"
    log(f"INFO config.database updated file={target}")
    st.rerun()

filename = "missing.db" if state.broken else "orders.db"
st.text(f"Configured database: {filename}")
if st.button("Fetch order", type="primary"):
    status = fetch_order(Path(state.workspace.name) / filename, log)
    if status is None and state.failed_at is None:
        state.failed_at = monotonic()
        state.recovery_seconds = None
    elif status is not None and state.failed_at is not None:
        state.recovery_seconds = monotonic() - state.failed_at
        state.failed_at = None
        log(f"INFO orders.recovery verified id={ORDER_ID} elapsed_seconds={state.recovery_seconds:.2f}")
    state.result = f"{ORDER_ID} · {status}" if status else "Order service unavailable"
if state.result:
    if state.result == "Order service unavailable":
        st.error(state.result)
    else:
        st.success(state.result)

if state.failed_at is not None:
    st.caption("Awaiting a successful order fetch to confirm recovery.")
elif state.recovery_seconds is not None:
    st.metric("Failed fetch to confirmed recovery", f"{state.recovery_seconds:.2f} s")

st.subheader("Service logs")
if state.events:
    st.code("\n".join(state.events), language="text")
    st.download_button("Download logs", "\n".join(state.events), "fixpilot.log")
else:
    st.caption("Fetch the order to capture the first request.")

if st.button("Reset demo"):
    state.events = []
    state.failed_at = None
    state.recovery_seconds = None
    state.broken = False
    state.result = ""
    st.rerun()

st.subheader("Sample incident logs")
sample_dir = Path(__file__).parent / "public" / "samples"
labels = json.loads((sample_dir / "labels.json").read_text(encoding="utf-8"))
sample = st.selectbox("Choose a synthetic incident", sorted(labels), index=None,
                      format_func=lambda key: f"{key} · {labels[key]}")
if sample:
    st.code((sample_dir / f"{sample}.txt").read_text(encoding="utf-8"), language="text")
