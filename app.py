from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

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


def log(message):
    now = datetime.now(timezone.utc).strftime("%H:%M:%S")
    state.events.append(f"{len(state.events) + 1:03d}  {now}Z  {message}")


st.title("FixPilot AI")
st.subheader("Order service")
st.caption(f"Demo order · {ORDER_ID}")
if st.button("Restore database path" if state.broken else "Use missing database path"):
    state.broken = not state.broken
    state.result = ""
    log("INFO config.database updated")
    st.rerun()

filename = "missing.db" if state.broken else "orders.db"
st.text(f"Configured database: {filename}")
if st.button("Fetch order", type="primary"):
    status = fetch_order(Path(state.workspace.name) / filename, log)
    state.result = f"{ORDER_ID} · {status}" if status else "Order service unavailable"
if state.result:
    if state.result == "Order service unavailable":
        st.error(state.result)
    else:
        st.success(state.result)

st.subheader("Service logs")
if state.events:
    st.code("\n".join(state.events), language="text")
    st.download_button("Download logs", "\n".join(state.events), "fixpilot.log")
else:
    st.caption("Fetch the order to capture the first request.")

if st.button("Reset demo"):
    state.events = []
    state.broken = False
    state.result = ""
    st.rerun()
