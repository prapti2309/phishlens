import { useCallback, useEffect, useMemo, useState } from "react";
import { EmptyState, MetricCard, PageHeader, RiskBadge } from "../components/ui";
import { apiUrl } from "../lib/api";

interface HistoryItem {
  id: number;
  inputType: string;
  inputPreview: string;
  predictedClass: string;
  confidence: number;
  threatScore: number;
  modelVersion: string;
  analysisResult: string;
  createdAt: string;
}

function bandFromScore(score: number): string {
  if (score > 59) return "High risk";
  if (score > 29) return "Caution";
  return "Low risk";
}

export function HistoryPage() {
  const [items, setItems] = useState<HistoryItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [search, setSearch] = useState("");
  const [clsFilter, setClsFilter] = useState("All");
  const [riskFilter, setRiskFilter] = useState("All");
  const [sortOrder, setSortOrder] = useState<"newest" | "oldest">("newest");
  const [page, setPage] = useState(1);
  const [selected, setSelected] = useState<HistoryItem | null>(null);
  const [confirmDeleteId, setConfirmDeleteId] = useState<number | null>(null);
  const [reportStatus, setReportStatus] = useState<string | null>(null);
  const pageSize = 10;

  const load = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await fetch(apiUrl("/api/v1/history"), { credentials: "include" });
      if (res.status === 401) throw new Error("Sign in to access your Investigation Centre.");
      if (!res.ok) throw new Error(`API returned ${res.status}`);
      const data = await res.json();
      setItems(data.items || []);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load investigations.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  const filtered = useMemo(() => {
    const q = search.trim().toLowerCase();
    const list = items.filter((item) => {
      if (q && !item.inputPreview.toLowerCase().includes(q)) return false;
      if (clsFilter !== "All" && item.predictedClass !== clsFilter) return false;
      if (riskFilter !== "All" && bandFromScore(item.threatScore) !== riskFilter) return false;
      return true;
    });
    return sortOrder === "oldest" ? [...list].reverse() : list;
  }, [items, search, clsFilter, riskFilter, sortOrder]);

  const totalPages = Math.max(1, Math.ceil(filtered.length / pageSize));
  const paged = filtered.slice((page - 1) * pageSize, page * pageSize);

  const handleDelete = async (id: number) => {
    await fetch(apiUrl(`/api/v1/history/${id}`), { method: "DELETE", credentials: "include" });
    setConfirmDeleteId(null);
    if (selected?.id === id) setSelected(null);
    load();
  };

  const handleGeneratePdf = async (item: HistoryItem) => {
    setReportStatus("Generating PDF...");
    try {
      const res = await fetch(apiUrl("/api/v1/reports/generate"), {
        method: "POST",
        credentials: "include",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text: item.inputPreview }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || "Report generation failed.");
      setReportStatus(`Report ready: ${data.key}`);
    } catch (err) {
      setReportStatus(err instanceof Error ? err.message : "Report unavailable.");
    }
  };

  const phishingCount = items.filter((i) => i.predictedClass === "Phishing / Scam").length;
  const legitCount = items.filter((i) => i.predictedClass === "Legitimate").length;
  const highRiskCount = items.filter((i) => i.threatScore > 59).length;

  return (
    <div>
      <PageHeader
        title="Investigation Centre"
        subtitle="Review, search and investigate your previous security analyses."
      />

      <div className="sn-grid-4" style={{ marginBottom: "1rem" }}>
        <MetricCard label="Total Investigations" value={String(items.length)} />
        <MetricCard label="Phishing Detections" value={String(phishingCount)} />
        <MetricCard label="Legitimate Messages" value={String(legitCount)} />
        <MetricCard label="High-Risk" value={String(highRiskCount)} />
      </div>

      <div className="sn-card" style={{ display: "flex", flexWrap: "wrap", gap: "0.5rem", alignItems: "center" }}>
        <input
          type="text"
          placeholder="Search message preview..."
          value={search}
          onChange={(e) => { setSearch(e.target.value); setPage(1); }}
          style={{ flex: "1 1 200px", padding: "0.5rem", background: "var(--elevated)", color: "var(--text)", border: "1px solid var(--border)", borderRadius: 6 }}
        />
        <select value={clsFilter} onChange={(e) => { setClsFilter(e.target.value); setPage(1); }} style={{ padding: "0.5rem", background: "var(--elevated)", color: "var(--text)", border: "1px solid var(--border)", borderRadius: 6 }}>
          <option value="All">All classes</option>
          <option value="Phishing / Scam">Phishing / Scam</option>
          <option value="Legitimate">Legitimate</option>
        </select>
        <select value={riskFilter} onChange={(e) => { setRiskFilter(e.target.value); setPage(1); }} style={{ padding: "0.5rem", background: "var(--elevated)", color: "var(--text)", border: "1px solid var(--border)", borderRadius: 6 }}>
          <option value="All">All risk levels</option>
          <option value="High risk">High risk</option>
          <option value="Caution">Caution</option>
          <option value="Low risk">Low risk</option>
        </select>
        <select value={sortOrder} onChange={(e) => setSortOrder(e.target.value as "newest" | "oldest")} style={{ padding: "0.5rem", background: "var(--elevated)", color: "var(--text)", border: "1px solid var(--border)", borderRadius: 6 }}>
          <option value="newest">Newest first</option>
          <option value="oldest">Oldest first</option>
        </select>
        <button className="sn-btn-secondary" onClick={() => { setSearch(""); setClsFilter("All"); setRiskFilter("All"); setPage(1); }}>
          Clear filters
        </button>
      </div>

      {loading && <div className="sn-card">Loading investigations...</div>}
      {error && <EmptyState message={error} />}
      {!loading && !error && paged.length === 0 && (
        <EmptyState message="No investigations match your current filters." />
      )}

      {!loading && !error && paged.map((item) => (
        <div key={item.id} className="sn-card" style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: "0.5rem" }}>
          <div style={{ minWidth: 0, flex: "1 1 260px", cursor: "pointer" }} onClick={() => setSelected(item)}>
            <div style={{ fontWeight: 600, whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis" }}>
              {item.inputPreview}
            </div>
            <div style={{ color: "var(--muted)", fontSize: "0.78rem", marginTop: "0.2rem" }}>
              {item.predictedClass} · ML {(item.confidence * 100).toFixed(1)}% · {item.createdAt}
            </div>
          </div>
          <div style={{ display: "flex", alignItems: "center", gap: "0.5rem" }}>
            <RiskBadge band={bandFromScore(item.threatScore)} score={item.threatScore} />
            <button className="sn-btn-secondary" onClick={() => setSelected(item)}>Inspect</button>
            {confirmDeleteId === item.id ? (
              <>
                <button className="sn-btn-primary" onClick={() => handleDelete(item.id)}>Confirm</button>
                <button className="sn-btn-secondary" onClick={() => setConfirmDeleteId(null)}>Cancel</button>
              </>
            ) : (
              <button className="sn-btn-secondary" onClick={() => setConfirmDeleteId(item.id)}>Delete</button>
            )}
          </div>
        </div>
      ))}

      {filtered.length > pageSize && (
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginTop: "0.75rem" }}>
          <button className="sn-btn-secondary" disabled={page <= 1} onClick={() => setPage((p) => p - 1)}>Previous</button>
          <span style={{ color: "var(--muted)", fontSize: "0.85rem" }}>Page {page} of {totalPages} ({filtered.length} records)</span>
          <button className="sn-btn-secondary" disabled={page >= totalPages} onClick={() => setPage((p) => p + 1)}>Next</button>
        </div>
      )}

      {selected && (
        <div className="sn-card" style={{ marginTop: "1rem", borderColor: "var(--accent)" }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
            <strong>Investigation #{selected.id}</strong>
            <button className="sn-btn-secondary" onClick={() => setSelected(null)}>Close</button>
          </div>
          <div style={{ color: "var(--muted)", fontSize: "0.82rem", margin: "0.4rem 0" }}>
            {selected.predictedClass} · ML {(selected.confidence * 100).toFixed(1)}% · Risk {selected.threatScore}/100 · Model v{selected.modelVersion}
          </div>
          <div style={{ whiteSpace: "pre-wrap", padding: "0.6rem", background: "var(--elevated)", borderRadius: 6, marginBottom: "0.6rem" }}>
            {selected.inputPreview}
          </div>
          <button className="sn-btn-primary" onClick={() => handleGeneratePdf(selected)}>Generate PDF Report</button>
          {reportStatus && <div style={{ color: "var(--muted)", fontSize: "0.82rem", marginTop: "0.4rem" }}>{reportStatus}</div>}
        </div>
      )}
    </div>
  );
}
