import { useEffect, useState } from "react";
import { apiUrl } from "../lib/api";

interface AnalyticsData {
  total: number;
  lowRisk: number;
  caution: number;
  highRisk: number;
}

export function ThreatAnalyticsPage() {
  const [data, setData] = useState<AnalyticsData | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetch(apiUrl("/api/v1/analytics"), { credentials: "include" })
      .then(async (res) => {
        if (res.status === 401) throw new Error("Sign in to view your personal threat analytics.");
        if (!res.ok) throw new Error(`API returned ${res.status}`);
        return res.json();
      })
      .then(setData)
      .catch((err) => setError(err instanceof Error ? err.message : "Unavailable"));
  }, []);

  return (
    <div>
      <h2 style={{ margin: "0 0 0.25rem 0" }}>Threat Analytics</h2>
      <p style={{ color: "var(--muted)", marginTop: 0 }}>Personal analysis metrics from Cloudflare D1.</p>
      {error && <div className="sn-card" style={{ color: "var(--muted)" }}>{error}</div>}
      {data && (
        <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(150px, 1fr))", gap: "0.75rem" }}>
          <div className="sn-card"><div>Total</div><strong>{data.total}</strong></div>
          <div className="sn-card"><div>Low risk</div><strong>{data.lowRisk}</strong></div>
          <div className="sn-card"><div>Caution</div><strong>{data.caution}</strong></div>
          <div className="sn-card"><div>High risk</div><strong>{data.highRisk}</strong></div>
        </div>
      )}
    </div>
  );
}
