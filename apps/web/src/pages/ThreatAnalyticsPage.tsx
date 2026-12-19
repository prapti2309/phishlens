import { useEffect, useState } from "react";
import { apiUrl } from "../lib/api";

interface TimelinePoint {
  date?: string;
  label?: string;
  count?: number;
  total?: number;
}

interface AnalyticsData {
  total?: number;
  phishing?: number;
  legitimate?: number;
  by_method?: Record<string, number>;
  high_risk_count?: number;
  timeline?: TimelinePoint[];
}

export function ThreatAnalyticsPage() {
  const [data, setData] = useState<AnalyticsData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetch(apiUrl("/api/v1/analytics"), { credentials: "include" })
      .then((r) => {
        if (!r.ok) throw new Error("Failed to load analytics");
        return r.json();
      })
      .then((d) => setData(d))
      .catch(() => setError("Unable to load analytics data."))
      .finally(() => setLoading(false));
  }, []);

  const total = data?.total ?? 0;
  const phishing = data?.phishing ?? 0;
  const legitimate = data?.legitimate ?? 0;
  const phishPct = total > 0 ? Math.round((phishing / total) * 100) : 0;
  const timeline = data?.timeline || [];
  const maxBar = Math.max(1, ...timeline.map((t) => t.count ?? t.total ?? 0));

  return (
    <div>
      <div className="pl-page-header">
        <div>
          <h1 className="pl-page-title">Analytics</h1>
          <p className="pl-page-sub">Threat volume, verdict distribution, and analysis method breakdown.</p>
        </div>
      </div>

      {loading ? (
        <div className="pl-card" style={{ color: "var(--muted)" }}>Loading analytics...</div>
      ) : error ? (
        <div className="pl-alert pl-alert-danger">{error}</div>
      ) : (
        <div className="pl-grid-2">
          <div className="pl-card">
            <h2 className="pl-card-title">Total analyses over time ({total})</h2>
            {timeline.length === 0 ? (
              <div className="pl-well" style={{ color: "var(--muted)", fontSize: 12 }}>
                No time-series points recorded yet.
              </div>
            ) : (
              <div className="pl-well" style={{ display: "flex", alignItems: "flex-end", gap: 8, height: 140, paddingTop: 18 }}>
                {timeline.slice(-10).map((pt, idx) => {
                  const val = pt.count ?? pt.total ?? 0;
                  const h = Math.max(6, Math.round((val / maxBar) * 90));
                  return (
                    <div key={idx} style={{ flex: 1, display: "flex", flexDirection: "column", alignItems: "center", gap: 4 }}>
                      <div
                        title={`${pt.date || pt.label || ""}: ${val}`}
                        style={{ width: "100%", height: h, background: "var(--accent)", borderRadius: 4 }}
                      />
                      <span style={{ fontSize: 10, color: "var(--muted)" }}>
                        {(pt.date || pt.label || "").slice(-5)}
                      </span>
                    </div>
                  );
                })}
              </div>
            )}
          </div>

          <div className="pl-card">
            <h2 className="pl-card-title">Verdict distribution</h2>
            <div className="pl-well">
              <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 8 }}>
                <span style={{ color: "var(--danger)" }}>Phishing: {phishing} ({phishPct}%)</span>
                <span style={{ color: "var(--safe)" }}>Legitimate: {legitimate} ({100 - phishPct}%)</span>
              </div>
              <div style={{ height: 10, borderRadius: 999, background: "var(--surface-elevated)", overflow: "hidden", display: "flex" }}>
                <div style={{ width: `${phishPct}%`, background: "var(--danger)" }} />
                <div style={{ width: `${100 - phishPct}%`, background: "var(--safe)" }} />
              </div>
            </div>
          </div>

          <div className="pl-card">
            <h2 className="pl-card-title">Analysis method breakdown</h2>
            <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
              {Object.entries(data?.by_method || { text: total, email: 0, qr: 0 }).map(([method, count]) => (
                <div key={method} className="pl-well" style={{ display: "flex", justifyContent: "space-between", padding: "8px 12px" }}>
                  <span style={{ textTransform: "uppercase", fontSize: 12 }}>{method}</span>
                  <strong>{count}</strong>
                </div>
              ))}
            </div>
          </div>

          <div className="pl-card">
            <h2 className="pl-card-title">High-risk activity</h2>
            <div className="pl-well">
              <div style={{ fontSize: 28, fontWeight: 700, color: "var(--danger)" }}>{data?.high_risk_count ?? phishing}</div>
              <div style={{ color: "var(--muted)", fontSize: 12, marginTop: 4 }}>
                Messages scoring 60/100 or higher
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
