import { useState } from "react";
import { MetricCard, PageHeader, RiskBadge } from "../components/ui";
import { apiUrl } from "../lib/api";

interface PredictResult {
  label: string;
  probability: number;
  threshold: number;
  model_version: string;
  text_score: number;
  url_score: number | null;
  combined_score: number;
  risk_band: string;
  suspicious_phrases: string[];
}

export function AnalysePage() {
  const [text, setText] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<PredictResult | null>(null);

  const handleAnalyse = async () => {
    if (text.trim().length < 3) {
      setError("Please enter at least 3 characters.");
      return;
    }
    setLoading(true);
    setError(null);
    try {
      const res = await fetch(apiUrl("/api/v1/analyze/text"), {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text }),
      });
      if (!res.ok) {
        const errData = await res.json().catch(() => ({}));
        throw new Error(errData.error || `API returned ${res.status}`);
      }
      setResult(await res.json());
    } catch (err) {
      setError(err instanceof Error ? err.message : "Analysis failed.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <PageHeader
        title="Know before you click."
        subtitle="Understand suspicious messages with explainable machine learning."
      />
      <textarea
        value={text}
        onChange={(e) => setText(e.target.value)}
        maxLength={10000}
        rows={6}
        placeholder="Paste a suspicious message here..."
        style={{
          width: "100%",
          background: "var(--surface)",
          color: "var(--text)",
          border: "1px solid var(--border)",
          borderRadius: 8,
          padding: "0.75rem",
          fontFamily: "inherit",
          fontSize: "0.95rem",
        }}
      />
      <div style={{ display: "flex", justifyContent: "space-between", marginTop: "0.5rem", gap: "0.5rem" }}>
        <div style={{ display: "flex", gap: "0.5rem" }}>
          <button className="sn-btn-primary" onClick={handleAnalyse} disabled={loading}>
            {loading ? "Analysing..." : "Analyse message"}
          </button>
          <button className="sn-btn-secondary" onClick={() => { setText(""); setResult(null); setError(null); }}>
            Clear input
          </button>
        </div>
        <span style={{ color: "var(--muted)", fontSize: "0.8rem" }}>{text.length.toLocaleString()} / 10,000</span>
      </div>

      {error && (
        <div className="sn-card" style={{ marginTop: "1rem", borderColor: "var(--danger)", color: "var(--danger)" }}>
          {error}
        </div>
      )}

      {result && (
        <div style={{ marginTop: "1.25rem", display: "flex", flexDirection: "column", gap: "0.75rem" }}>
          <div className="sn-card" style={{ marginBottom: 0 }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: "0.5rem" }}>
              <strong style={{ fontSize: "1.1rem" }}>{result.label}</strong>
              <RiskBadge band={result.risk_band} score={result.combined_score} />
            </div>
            <div style={{ color: "var(--muted)", fontSize: "0.82rem", marginTop: "0.4rem" }}>
              Model v{result.model_version} · Decision threshold {result.threshold}
            </div>
          </div>
          <div className="sn-grid-3">
            <MetricCard label="ML Probability" value={`${(result.probability * 100).toFixed(1)}%`} subtext="Logistic Regression" />
            <MetricCard label="URL Heuristic" value={result.url_score !== null ? `${result.url_score}/100` : "No URL"} subtext="Static inspection" />
            <MetricCard label="Combined Score" value={`${result.combined_score}/100`} subtext={result.risk_band} />
          </div>
        </div>
      )}
    </div>
  );
}
