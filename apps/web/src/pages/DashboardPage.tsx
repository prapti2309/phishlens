import { useCallback, useEffect, useState } from "react";
import type { PageId } from "../components/Sidebar";
import { EmptyState, MetricCard, PageHeader, RiskBadge } from "../components/ui";
import { apiUrl } from "../lib/api";

interface AnalyticsData {
  total: number;
  lowRisk: number;
  caution: number;
  highRisk: number;
}

interface HistoryItem {
  id: number;
  inputPreview: string;
  predictedClass: string;
  threatScore: number;
  createdAt: string;
}

interface ModelInfo {
  model_version: string;
  model_loaded: boolean;
  threshold: number;
  model_type: string;
}

function bandFromScore(score: number): string {
  if (score > 59) return "High risk";
  if (score > 29) return "Caution";
  return "Low risk";
}

export function DashboardPage({ onNavigate }: { onNavigate: (page: PageId) => void }) {
  const [analytics, setAnalytics] = useState<AnalyticsData | null>(null);
  const [history, setHistory] = useState<HistoryItem[]>([]);
  const [modelInfo, setModelInfo] = useState<ModelInfo | null>(null);
  const [inferenceHealthy, setInferenceHealthy] = useState<boolean | null>(null);
  const [authError, setAuthError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  const loadAll = useCallback(async () => {
    setLoading(true);
    setAuthError(null);
    try {
      const [aRes, hRes, mRes, infRes] = await Promise.all([
        fetch(apiUrl("/api/v1/analytics"), { credentials: "include" }),
        fetch(apiUrl("/api/v1/history"), { credentials: "include" }),
        fetch(apiUrl("/api/v1/model/insights")),
        fetch(apiUrl("/api/health/inference")),
      ]);

      if (aRes.status === 401 || hRes.status === 401) {
        setAuthError("Sign in to view your personal security overview.");
      } else {
        if (aRes.ok) setAnalytics(await aRes.json());
        if (hRes.ok) {
          const hData = await hRes.json();
          setHistory((hData.items || []).slice(0, 5));
        }
      }
      if (mRes.ok) setModelInfo(await mRes.json());
      setInferenceHealthy(infRes.ok);
    } catch {
      setInferenceHealthy(false);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadAll();
  }, [loadAll]);

  const phishingCount = history.filter((h) => h.predictedClass === "Phishing / Scam").length;
  const legitCount = history.filter((h) => h.predictedClass === "Legitimate").length;
  const detectionRate =
    analytics && analytics.total > 0 ? `${((analytics.highRisk / analytics.total) * 100).toFixed(1)}%` : "—";

  return (
    <div>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", flexWrap: "wrap", gap: "0.75rem" }}>
        <PageHeader
          title="Security Overview"
          subtitle="Monitor your phishing detection activity and threat exposure."
        />
        <div style={{ display: "flex", alignItems: "center", gap: "0.5rem" }}>
          <span style={{ color: "var(--muted)", fontSize: "0.8rem" }}>{new Date().toLocaleDateString()}</span>
          <button className="sn-btn-secondary" onClick={loadAll} disabled={loading}>
            {loading ? "Refreshing..." : "Refresh"}
          </button>
        </div>
      </div>

      {authError && <EmptyState message={authError} />}

      <div className="sn-grid-4" style={{ marginBottom: "1rem" }}>
        <MetricCard label="Total Analyses" value={analytics ? String(analytics.total) : "—"} subtext="All-time user records" />
        <MetricCard label="Phishing Detected" value={analytics ? String(phishingCount) : "—"} subtext="Recent sample" />
        <MetricCard label="Legitimate Messages" value={analytics ? String(legitCount) : "—"} subtext="Recent sample" />
        <MetricCard label="High-Risk Rate" value={detectionRate} subtext="Score > 59/100" />
      </div>

      <div className="sn-grid-2" style={{ marginBottom: "1rem" }}>
        <div className="sn-card" style={{ marginBottom: 0 }}>
          <div style={{ fontWeight: 600, marginBottom: "0.6rem" }}>Quick Analysis</div>
          <div style={{ display: "flex", flexWrap: "wrap", gap: "0.5rem" }}>
            <button className="sn-btn-primary" onClick={() => onNavigate("analyse")}>Analyse Message</button>
            <button className="sn-btn-secondary" onClick={() => onNavigate("email")}>Email Analyzer</button>
            <button className="sn-btn-secondary" onClick={() => onNavigate("qr")}>QR Scanner</button>
          </div>
        </div>

        <div className="sn-card" style={{ marginBottom: 0 }}>
          <div style={{ fontWeight: 600, marginBottom: "0.4rem" }}>Model Health</div>
          <div style={{ fontSize: "0.85rem", color: "var(--muted)" }}>
            Inference:{" "}
            <strong style={{ color: inferenceHealthy ? "var(--success)" : "var(--danger)" }}>
              {inferenceHealthy === null ? "Checking..." : inferenceHealthy ? "Healthy" : "Unavailable"}
            </strong>
          </div>
          <div style={{ fontSize: "0.85rem", color: "var(--muted)", marginTop: "0.25rem" }}>
            {modelInfo
              ? `${modelInfo.model_type} · v${modelInfo.model_version} · Threshold ${modelInfo.threshold}`
              : "Model metadata unavailable"}
          </div>
        </div>
      </div>

      <div className="sn-card">
        <div style={{ fontWeight: 600, marginBottom: "0.6rem" }}>Recent Activity</div>
        {history.length === 0 ? (
          <div style={{ color: "var(--muted)", fontSize: "0.85rem" }}>No recent analyses recorded.</div>
        ) : (
          history.map((item) => (
            <div
              key={item.id}
              style={{
                display: "flex",
                justifyContent: "space-between",
                alignItems: "center",
                padding: "0.5rem 0",
                borderTop: "1px solid var(--border)",
                gap: "0.5rem",
              }}
            >
              <div style={{ minWidth: 0 }}>
                <div style={{ fontSize: "0.88rem", whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis" }}>
                  {item.inputPreview}
                </div>
                <div style={{ fontSize: "0.75rem", color: "var(--muted)" }}>{item.createdAt}</div>
              </div>
              <RiskBadge band={bandFromScore(item.threatScore)} score={item.threatScore} />
            </div>
          ))
        )}
      </div>
    </div>
  );
}
