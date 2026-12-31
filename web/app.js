"use strict";
const $ = (id) => document.getElementById(id);
let lastReport = "";
async function health() {
  try {
    const response = await fetch("/api/health", {cache:"no-store"});
    if (!response.ok) throw new Error("unavailable");
    const data = await response.json();
    $("status").textContent = data.live_enabled ? "● Service ready · live enabled" : "● Service ready · demo";
  } catch { $("status").textContent = "Service unavailable"; }
}
$("mode").addEventListener("change", () => {
  $("token-section").hidden = $("mode").value !== "live";
  $("token").required = $("mode").value === "live";
  if ($("mode").value !== "live") $("token").value = "";
});
document.querySelectorAll("[data-query]").forEach(button => {
  button.addEventListener("click", () => { $("query").value = button.dataset.query; $("query").focus(); });
});
$("research-form").addEventListener("submit", async event => {
  event.preventDefault();
  const mode = $("mode").value;
  $("run").disabled = true;
  $("download").disabled = true;
  $("output").hidden = true;
  $("message").dataset.error = "false";
  $("message").textContent = mode === "demo" ? "Running offline research…" : "Running live research. Provider requests may take a few minutes…";
  const headers = {"Content-Type":"application/json"};
  if (mode === "live") headers.Authorization = "Bearer " + $("token").value;
  try {
    const response = await fetch("/api/research", {
      method:"POST", headers, body:JSON.stringify({query:$("query").value, mode}), cache:"no-store"
    });
    const data = await response.json();
    if (!response.ok) throw new Error(typeof data.detail === "string" ? data.detail : "Check your query or try again.");
    lastReport = data.report;
    const observations = data.observations || [];
    $("success").textContent = observations.filter(x => x.ok).length;
    $("failed").textContent = observations.filter(x => !x.ok).length;
    $("provider").textContent = data.narrative_provider === "openai" ? "OpenAI" : "Local fallback";
    $("report").textContent = lastReport;
    $("tool-count").textContent = "(" + observations.length + ")";
    $("tools").replaceChildren(...observations.map(obs => {
      const item = document.createElement("li");
      item.textContent = (obs.ok ? "✓ " : "× ") + (obs.tool || "Tool") + (obs.error ? " — " + obs.error : "");
      return item;
    }));
    $("message").textContent = mode === "demo" ? "Offline demo complete. No live data or LLM calls." : "Live request complete. Review provider status and limitations below.";
    $("output").hidden = false;
    $("download").disabled = false;
  } catch (error) {
    $("message").dataset.error = "true";
    $("message").textContent = error.message || "Research failed.";
  } finally {
    $("run").disabled = false;
  }
});
$("download").addEventListener("click", () => {
  const url = URL.createObjectURL(new Blob([lastReport], {type:"text/markdown;charset=utf-8"}));
  const link = document.createElement("a");
  link.href = url;
  link.download = "afra-research.md";
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
});
health();
