from datetime import datetime, timezone
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic

import streamlit as st

from orders import ORDER_ID, fetch_order, seed_database
from diagnosis import LIMIT, diagnose, model_review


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


def request_order():
    filename = "missing.db" if state.broken else "orders.db"
    status = fetch_order(Path(state.workspace.name) / filename, log)
    if status is None and state.failed_at is None:
        state.failed_at = monotonic()
        state.recovery_seconds = None
    elif status is not None and state.failed_at is not None:
        state.recovery_seconds = monotonic() - state.failed_at
        state.failed_at = None
        log(f"INFO orders.recovery verified id={ORDER_ID} elapsed_seconds={state.recovery_seconds:.2f}")
    state.result = f"{ORDER_ID} · {status}" if status else "Order service unavailable"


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
st.button("Fetch order", type="primary", on_click=request_order)
if state.failed_at is not None:
    st.button("Verify recovery", on_click=request_order)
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

st.subheader("Diagnose an incident")
source = st.radio("Log source", ["Order service", "Selected sample", "Upload a log"], horizontal=True)
text = "\n".join(state.events)
if source == "Selected sample":
    text = (sample_dir / f"{sample}.txt").read_text(encoding="utf-8") if sample else ""
elif source == "Upload a log":
    upload = st.file_uploader("UTF-8 text log, up to 96 KiB", type=["log", "txt"])
    text = ""
    if upload:
        if upload.size > LIMIT:
            st.error("Choose a log of 96 KiB or smaller.")
        else:
            try:
                text = upload.getvalue().decode("utf-8-sig")
            except UnicodeError:
                st.error("Choose a UTF-8 text log.")
review = st.checkbox("Request hosted AI review of redacted lines (when configured)")
if st.button("Analyze log", disabled=not text.strip()):
    try:
        report = diagnose(text)
        if review:
            model_review(report)
        st.caption(report["method"])
        if "notice" in report:
            st.info(report["notice"])
        st.subheader(report["cause"])
        st.text(report["symptom"])
        for number in report["citations"]:
            with st.expander(f"Evidence · line {number}"):
                st.code(report["lines"][number-1], language="text")
        for numbers in report["repeated"]:
            with st.expander(f"{len(numbers)} occurrences · first seen on line {numbers[0]}"):
                st.code(report["lines"][numbers[0]-1], language="text")
                st.write("Lines: " + ", ".join(map(str, numbers)))
        st.write(report["action"])
        st.write(report["verify"])
    except ValueError as error:
        st.error(str(error))
