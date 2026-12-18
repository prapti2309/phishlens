document.getElementById("scanBtn").addEventListener("click", async () => {
  const resultEl = document.getElementById("result");
  const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
  const url = tab?.url || "";
  if (!url.startsWith("http://") && !url.startsWith("https://")) {
    resultEl.style.display = "block";
    resultEl.textContent = "Skipped: internal or non-HTTP(S) browser page.";
    return;
  }
  resultEl.style.display = "block";
  resultEl.textContent = "Analysing...";
  try {
    const resp = await fetch("http://127.0.0.1:8787/api/v1/analyze/text", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text: url }),
    });
    const data = await resp.json();
    resultEl.textContent = resp.ok
      ? `${data.label} (${data.risk_band} · ${data.combined_score}/100)`
      : `Error: ${data.error || resp.status}`;
  } catch {
    resultEl.textContent = "PhishLens API unreachable.";
  }
});
