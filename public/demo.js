const element = id => document.getElementById(id);
let broken = false;
let failedAt = null;
const events = [];

function log(message) {
  const number = String(events.length + 1).padStart(3, "0");
  events.push(number + "  " + new Date().toISOString() + "  " + message);
  element("logs").textContent = events.join("\n");
  element("download").disabled = false;
}

element("toggle").onclick = () => {
  broken = !broken;
  const filename = broken ? "missing.db" : "orders.db";
  element("path").textContent = filename;
  element("toggle").textContent = broken ? "Restore database path" : "Use missing database path";
  element("result").textContent = "";
  log("INFO config.database updated file=" + filename);
};

element("fetch").onclick = async () => {
  const controls = ["fetch", "toggle", "reset"].map(element);
  controls.forEach(button => button.disabled = true);
  try {
    const response = await fetch("/api/order?mode=" + (broken ? "missing" : "healthy"));
    const data = await response.json();
    data.events.forEach(log);
    if (response.ok) {
      element("result").textContent = data.order + " · " + data.status;
      if (failedAt !== null) {
        const duration = ((performance.now() - failedAt) / 1000).toFixed(2);
        element("timer").textContent = "Failed fetch to confirmed recovery: " + duration + " s";
        log("INFO orders.recovery verified id=" + data.order + " elapsed_seconds=" + duration);
        failedAt = null;
      }
    } else {
      failedAt ??= performance.now();
      element("result").textContent = "Order service unavailable";
      element("timer").textContent = "Awaiting a successful order fetch to confirm recovery.";
    }
  } catch {
    element("result").textContent = "Could not reach the demo service. Retry the request.";
  } finally {
    controls.forEach(button => button.disabled = false);
  }
};

element("download").onclick = () => {
  const url = URL.createObjectURL(new Blob([events.join("\n")], {type: "text/plain"}));
  const link = document.createElement("a");
  link.href = url;
  link.download = "fixpilot.log";
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
};
element("reset").onclick = () => location.reload();
