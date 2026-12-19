export interface FeatureSignal {
  feature?: string;
  token?: string;
  weight?: number;
  contribution?: number;
}

export interface AnalysisResultData {
  prediction: string;
  probability?: number;
  phishing_probability?: number;
  risk_score: number;
  threshold?: number;
  model_version?: string;
  extracted_urls?: string[];
  signals?: FeatureSignal[];
  top_features?: FeatureSignal[];
  recommended_action?: string;
  explanation?: string;
}

export function AnalysisResultView({ result }: { result: AnalysisResultData }) {
  const isPhish = result.prediction.toLowerCase().includes("phish") || result.risk_score >= 60;
  const probPct = Math.round(((result.phishing_probability ?? result.probability ?? 0) as number) * 100);
  const signals = result.signals || result.top_features || [];
  const score = Math.max(0, Math.min(100, Math.round(result.risk_score ?? 0)));
  const radius = 34;
  const circumference = 2 * Math.PI * radius;
  const dashOffset = circumference * (1 - score / 100);

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
      <div
        className="pl-card"
        style={{
          borderColor: isPhish ? "rgba(239, 68, 68, 0.55)" : "rgba(34, 197, 94, 0.45)",
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          gap: 16,
          flexWrap: "wrap",
        }}
      >
        <div>
          <div className="pl-label">Threat Score</div>
          <div style={{ fontSize: 28, fontWeight: 700, color: isPhish ? "var(--danger)" : "var(--safe)" }}>
            {score} / 100
          </div>
        </div>
        <div style={{ textAlign: "right" }}>
          <span className={`pl-badge ${isPhish ? "pl-badge-danger" : "pl-badge-safe"}`} style={{ fontSize: 13 }}>
            {result.prediction}
          </span>
          <div style={{ fontSize: 12, color: "var(--muted)", marginTop: 6 }}>
            ML Probability: {probPct}% · Threshold: {result.threshold ?? 0.55}
          </div>
        </div>
      </div>

      <div className="pl-grid-2">
        <div className="pl-card">
          <h2 className="pl-card-title">Detection signals</h2>
          {signals.length === 0 ? (
            <div style={{ color: "var(--muted)", fontSize: 12 }}>No token-level weights returned.</div>
          ) : (
            <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
              {signals.slice(0, 6).map((s, idx) => (
                <div key={idx} className="pl-well" style={{ display: "flex", justifyContent: "space-between", padding: "8px 12px" }}>
                  <span>{s.feature || s.token || "signal"}</span>
                  <strong style={{ color: (s.weight ?? s.contribution ?? 0) >= 0 ? "var(--danger)" : "var(--safe)" }}>
                    {(s.weight ?? s.contribution ?? 0).toFixed(3)}
                  </strong>
                </div>
              ))}
            </div>
          )}
        </div>

        <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
          <div className="pl-card">
            <h2 className="pl-card-title">Extracted URL &amp; Action</h2>
            <div className="pl-well" style={{ marginBottom: 12 }}>
              <div className="pl-label">Extracted URLs</div>
              {result.extracted_urls && result.extracted_urls.length > 0 ? (
                <ul style={{ margin: 0, paddingLeft: 16 }}>
                  {result.extracted_urls.map((u, i) => (
                    <li key={i} style={{ wordBreak: "break-all" }}>{u}</li>
                  ))}
                </ul>
              ) : (
                <span style={{ color: "var(--muted)" }}>No URLs detected.</span>
              )}
            </div>
            <div className="pl-well">
              <div className="pl-label">Recommended user action</div>
              <div>
                {result.recommended_action ||
                  (isPhish
                    ? "Do not click links or reply. Verify through official channels."
                    : "No immediate threat indicators found.")}
              </div>
            </div>
          </div>

          <div className="pl-card" style={{ display: "flex", alignItems: "center", gap: 18 }}>
            <svg width="88" height="88" viewBox="0 0 88 88" aria-label={`Threat score ${score} out of 100`}>
              <circle cx="44" cy="44" r={radius} fill="none" stroke="var(--surface-elevated)" strokeWidth="8" />
              <circle
                cx="44"
                cy="44"
                r={radius}
                fill="none"
                stroke={isPhish ? "var(--danger)" : "var(--safe)"}
                strokeWidth="8"
                strokeDasharray={circumference}
                strokeDashoffset={dashOffset}
                strokeLinecap="round"
                transform="rotate(-90 44 44)"
              />
              <text x="44" y="48" textAnchor="middle" fill="var(--text)" fontSize="14" fontWeight="700">
                {score}%
              </text>
            </svg>
            <div>
              <h2 className="pl-card-title" style={{ marginBottom: 6 }}>Model &amp; scoring metadata</h2>
              <div style={{ fontSize: 12, color: "var(--muted)" }}>
                Model: {result.model_version || "v2.0.0"} · Threshold: {result.threshold ?? 0.55}
              </div>
              <div style={{ fontSize: 12, color: "var(--muted)", marginTop: 4 }}>
                ML Probability: {probPct}%
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
