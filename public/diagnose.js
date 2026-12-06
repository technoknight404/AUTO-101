const source = element("source");
const fileInput = element("file");
let revision = 0;
fetch("/api/diagnose").then(response => response.json()).then(settings => {
  element("review-option").hidden = settings.hostedReview !== true;
}).catch(() => { /* Offline analysis remains available. */ });

function clearReport() {
  revision += 1;
  element("analysis-status").textContent = "";
  element("report").hidden = true;
  fileInput.hidden = source.value !== "file";
}
source.onchange = clearReport;
fileInput.onchange = clearReport;
picker.addEventListener("change", () => {
  source.value = picker.value ? "sample" : "live";
  clearReport();
});

async function readInput() {
  if (source.value === "live") return events.join("\n");
  if (source.value === "sample") {
    if (!picker.value) throw new Error("Select a sample incident first.");
    const response = await fetch("/samples/" + picker.value + ".txt");
    if (!response.ok) throw new Error("Sample unavailable.");
    return response.text();
  }
  const file = fileInput.files[0];
  if (!file) throw new Error("Select a text log to upload.");
  if (file.size > 96 * 1024) throw new Error("Choose a log of 96 KiB or smaller.");
  return new TextDecoder("utf-8", {fatal: true}).decode(await file.arrayBuffer());
}

element("analyze").onclick = async () => {
  clearReport();
  const started = performance.now();
  const version = revision;
  const status = element("analysis-status");
  status.textContent = "Analyzing…";
  try {
    const input = await readInput();
    if (!input.trim()) throw new Error("Fetch an order or choose a nonempty log.");
    const response = await fetch("/api/diagnose", {method: "POST", body: input,
      headers: {"X-Model-Review": element("review").checked ? "yes" : "no"}});
    const data = await response.json();
    if (version !== revision) return;
    if (!response.ok) throw new Error(data.error || "Analysis failed.");
    element("cause").textContent = data.cause;
    element("symptom").textContent = data.symptom;
    element("action").textContent = data.action;
    element("verification").textContent = data.verify;
    const evidence = element("evidence");
    evidence.replaceChildren();
    for (const number of data.citations) {
      const detail = document.createElement("details");
      const summary = document.createElement("summary");
      summary.textContent = "Evidence · line " + number;
      const line = document.createElement("pre");
      line.textContent = data.lines[number - 1];
      detail.append(summary, line);
      evidence.append(detail);
    }
    for (const group of data.repeated || []) {
      const detail = document.createElement("details");
      const summary = document.createElement("summary");
      summary.textContent = group.length + " occurrences · first seen on line " + group[0];
      const message = document.createElement("pre");
      message.textContent = data.lines[group[0] - 1] + "\nLines: " + group.join(", ");
      detail.append(summary, message);
      evidence.append(detail);
    }
    element("retry").hidden = source.value !== "live";
    element("report").hidden = false;
    status.textContent = data.method + " · " + ((performance.now() - started) / 1000).toFixed(2) + " s. " + (data.notice || "");
  } catch (error) {
    if (version === revision) status.textContent = error.message;
  }
};
element("retry").onclick = () => {
  element("fetch").click();
  element("result").scrollIntoView({block: "center"});
};
