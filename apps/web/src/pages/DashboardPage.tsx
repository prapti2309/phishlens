import { useEffect, useState } from "react";
import { apiUrl } from "../lib/api";
import { authClient } from "../lib/authClient";
interface HistoryItem {
  id: string;
  input_preview?: string;
  message?: string;
  method?: string;
  risk_score?: number;
  prediction?: string;
  created_at?: string;
}

export function DashboardPage({ onNavigate }: { onNavigate: (path: string) => void }) {
  const { data: session } = authClient.useSession();
  const [items, setItems] = useState<HistoryItem[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let cancelled = false;
    fetch(apiUrl("/api/v1/history?limit=5"), { credentials: "include" })
      .then((r) => (r.ok ? r.json() : { items: [] }))
      .then((data) => {
        if (!cancelled) {
          setItems(Array.isArray(data?.items) ? data.items : Array.isArray(data) ? data : []);
        }
      })
      .catch(() => {
        if (!cancelled) setItems([]);
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });
    return () => {
      cancelled = true;
    };
  }, []);

  const total = items.length;
  const phishingCount = items.filter((i) => (i.prediction || "").toLowerCase().includes("phish")).length;
  const safeCount = total - phishingCount;
  const avgScore = total > 0 ? Math.round(items.reduce((acc, i) => acc + (i.risk_score ?? 0), 0) / total) : 0;

  const firstName = session?.user?.name?.split(" ")[0] || "Analyst";

  return (
    <div>
      <div className="pl-page-header">
        <div>
          <h1 className="pl-page-title">Welcome back, {firstName}</h1>
          <p className="pl-page-sub">Monitor recent threat detections, risk distribution, and quick scans.</p>
        </div>
        <button type="button" className="pl-btn pl-btn-primary" onClick={() => onNavigate("/analyse")}>
          Analyse Something
        </button>
      </div>

      <div className="pl-grid-4" style={{ marginBottom: 20 }}>
        <div className="pl-card">
          <div className="pl-label">Recent Analyses</div>
          <div style={{ fontSize: 24, fontWeight: 700 }}>{loading ? "—" : total}</div>
        </div>
        <div className="pl-card">
          <div className="pl-label">Phishing Detected</div>
          <div style={{ fontSize: 24, fontWeight: 700, color: "var(--danger)" }}>{loading ? "—" : phishingCount}</div>
        </div>
        <div className="pl-card">
          <div className="pl-label">Legitimate</div>
          <div style={{ fontSize: 24, fontWeight: 700, color: "var(--safe)" }}>{loading ? "—" : safeCount}</div>
        </div>
        <div className="pl-card">
          <div className="pl-label">Average Risk Score</div>
          <div style={{ fontSize: 24, fontWeight: 700 }}>{loading ? "—" : `${avgScore}/100`}</div>
        </div>
      </div>

      <div className="pl-grid-2">
        <div className="pl-card">
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 12 }}>
            <h2 className="pl-card-title" style={{ margin: 0 }}>Recent analyses</h2>
            <button type="button" className="pl-btn pl-btn-sm" onClick={() => onNavigate("/history")}>
              View all
            </button>
          </div>
          {loading ? (
            <div style={{ color: "var(--muted)" }}>Loading recent analyses...</div>
          ) : items.length === 0 ? (
            <div className="pl-well" style={{ color: "var(--muted)" }}>
              No saved analyses yet. Run a scan in Analyse to see results here.
            </div>
          ) : (
            <div className="pl-table-wrap">
              <table className="pl-table">
                <thead>
                  <tr>
                    <th>Input</th>
                    <th>Score</th>
                    <th>Verdict</th>
                  </tr>
                </thead>
                <tbody>
                  {items.map((item) => {
                    const isPhish = (item.prediction || "").toLowerCase().includes("phish");
                    return (
                      <tr key={item.id}>
                        <td style={{ maxWidth: 220, overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>
                          {item.input_preview || item.message || "Analysis record"}
                        </td>
                        <td>{item.risk_score ?? 0}</td>
                        <td>
                          <span className={`pl-badge ${isPhish ? "pl-badge-danger" : "pl-badge-safe"}`}>
                            {isPhish ? "Phishing" : "Legitimate"}
                          </span>
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          )}
        </div>

        <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
          <div className="pl-card">
            <h2 className="pl-card-title">Threat distribution</h2>
            <div className="pl-well">
              <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 8, fontSize: 12 }}>
                <span style={{ color: "var(--danger)" }}>Phishing ({phishingCount})</span>
                <span style={{ color: "var(--safe)" }}>Legitimate ({safeCount})</span>
              </div>
              <div style={{ height: 10, borderRadius: 999, background: "var(--surface-elevated)", overflow: "hidden", display: "flex" }}>
                <div
                  style={{
                    width: total > 0 ? `${(phishingCount / total) * 100}%` : "0%",
                    background: "var(--danger)",
                  }}
                />
                <div
                  style={{
                    width: total > 0 ? `${(safeCount / total) * 100}%` : "0%",
                    background: "var(--safe)",
                  }}
                />
              </div>
            </div>
          </div>

          <div className="pl-card">
            <h2 className="pl-card-title">Quick analysis</h2>
            <div style={{ display: "flex", flexWrap: "wrap", gap: 8 }}>
              <button type="button" className="pl-btn" onClick={() => onNavigate("/analyse")}>
                Text Message
              </button>
              <button type="button" className="pl-btn" onClick={() => onNavigate("/analyse")}>
                Email (.eml)
              </button>
              <button type="button" className="pl-btn" onClick={() => onNavigate("/analyse")}>
                QR Code
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
