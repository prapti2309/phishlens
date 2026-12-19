import { useEffect, useState } from "react";
import { AnalysisResultView, type AnalysisResultData } from "../components/AnalysisResultView";
import { apiUrl } from "../lib/api";

interface HistoryRecord {
  id: string;
  created_at?: string;
  input_preview?: string;
  message?: string;
  method?: string;
  risk_score?: number;
  prediction?: string;
  probability?: number;
  phishing_probability?: number;
  threshold?: number;
  model_version?: string;
  extracted_urls?: string[];
  signals?: AnalysisResultData["signals"];
  top_features?: AnalysisResultData["top_features"];
  recommended_action?: string;
}

export function HistoryPage() {
  const [items, setItems] = useState<HistoryRecord[]>([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState("");
  const [verdictFilter, setVerdictFilter] = useState("all");
  const [methodFilter, setMethodFilter] = useState("all");
  const [sortOrder, setSortOrder] = useState<"newest" | "oldest">("newest");
  const [selected, setSelected] = useState<AnalysisResultData | null>(null);

  const loadHistory = () => {
    setLoading(true);
    fetch(apiUrl("/api/v1/history"), { credentials: "include" })
      .then((r) => (r.ok ? r.json() : { items: [] }))
      .then((data) => {
        setItems(Array.isArray(data?.items) ? data.items : Array.isArray(data) ? data : []);
      })
      .catch(() => setItems([]))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadHistory();
  }, []);

  const handleOpen = async (item: HistoryRecord) => {
    try {
      const res = await fetch(apiUrl(`/api/v1/history/${item.id}`), { credentials: "include" });
      if (res.ok) {
        const detail = await res.json();
        setSelected({
          prediction: detail.prediction || item.prediction || "Unknown",
          risk_score: detail.risk_score ?? item.risk_score ?? 0,
          probability: detail.probability ?? item.probability,
          phishing_probability: detail.phishing_probability ?? item.phishing_probability,
          threshold: detail.threshold ?? item.threshold,
          model_version: detail.model_version ?? item.model_version,
          extracted_urls: detail.extracted_urls ?? item.extracted_urls,
          signals: detail.signals ?? item.signals,
          top_features: detail.top_features ?? item.top_features,
          recommended_action: detail.recommended_action ?? item.recommended_action,
        });
        return;
      }
    } catch {
      // fallback to row data
    }
    setSelected({
      prediction: item.prediction || "Unknown",
      risk_score: item.risk_score ?? 0,
      probability: item.probability,
      phishing_probability: item.phishing_probability,
      threshold: item.threshold,
      model_version: item.model_version,
      extracted_urls: item.extracted_urls,
      signals: item.signals,
      top_features: item.top_features,
      recommended_action: item.recommended_action,
    });
  };

  const handleDelete = async (id: string) => {
    const res = await fetch(apiUrl(`/api/v1/history/${id}`), {
      method: "DELETE",
      credentials: "include",
    });
    if (res.ok) {
      setItems((prev) => prev.filter((item) => item.id !== id));
    }
  };

  const filtered = items
    .filter((item) => {
      const text = (item.input_preview || item.message || "").toLowerCase();
      if (search && !text.includes(search.toLowerCase())) return false;
      const verdict = (item.prediction || "").toLowerCase();
      if (verdictFilter === "phishing" && !verdict.includes("phish")) return false;
      if (verdictFilter === "legitimate" && verdict.includes("phish")) return false;
      if (methodFilter !== "all" && (item.method || "text").toLowerCase() !== methodFilter) return false;
      return true;
    })
    .sort((a, b) => {
      const ta = new Date(a.created_at || 0).getTime();
      const tb = new Date(b.created_at || 0).getTime();
      return sortOrder === "newest" ? tb - ta : ta - tb;
    });

  return (
    <div>
      <div className="pl-page-header">
        <div>
          <h1 className="pl-page-title">Analysis History</h1>
          <p className="pl-page-sub">Search, filter, and manage your saved threat investigations.</p>
        </div>
        {selected && (
          <button type="button" className="pl-btn" onClick={() => setSelected(null)}>
            Close detail
          </button>
        )}
      </div>

      {selected && (
        <div style={{ marginBottom: 20 }}>
          <AnalysisResultView result={selected} />
        </div>
      )}

      <div className="pl-card" style={{ marginBottom: 16 }}>
        <div className="pl-grid-4">
          <input
            type="text"
            className="pl-input"
            placeholder="Search messages..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
          <select className="pl-select" value={verdictFilter} onChange={(e) => setVerdictFilter(e.target.value)}>
            <option value="all">All verdicts</option>
            <option value="phishing">Phishing</option>
            <option value="legitimate">Legitimate</option>
          </select>
          <select className="pl-select" value={methodFilter} onChange={(e) => setMethodFilter(e.target.value)}>
            <option value="all">All methods</option>
            <option value="text">Text</option>
            <option value="email">Email</option>
            <option value="qr">QR</option>
          </select>
          <select className="pl-select" value={sortOrder} onChange={(e) => setSortOrder(e.target.value as "newest" | "oldest")}>
            <option value="newest">Newest first</option>
            <option value="oldest">Oldest first</option>
          </select>
        </div>
      </div>

      <div className="pl-card">
        {loading ? (
          <div style={{ color: "var(--muted)" }}>Loading history...</div>
        ) : filtered.length === 0 ? (
          <div className="pl-well" style={{ color: "var(--muted)" }}>No matching analysis records found.</div>
        ) : (
          <div className="pl-table-wrap">
            <table className="pl-table">
              <thead>
                <tr>
                  <th>Date</th>
                  <th>Input summary</th>
                  <th>Method</th>
                  <th>Score</th>
                  <th>Verdict</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {filtered.map((item) => {
                  const isPhish = (item.prediction || "").toLowerCase().includes("phish");
                  return (
                    <tr key={item.id}>
                      <td style={{ whiteSpace: "nowrap", color: "var(--muted)" }}>
                        {item.created_at ? new Date(item.created_at).toLocaleDateString() : "—"}
                      </td>
                      <td style={{ maxWidth: 280, overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>
                        {item.input_preview || item.message || "—"}
                      </td>
                      <td style={{ textTransform: "uppercase", fontSize: 12 }}>{item.method || "text"}</td>
                      <td>{item.risk_score ?? 0}</td>
                      <td>
                        <span className={`pl-badge ${isPhish ? "pl-badge-danger" : "pl-badge-safe"}`}>
                          {isPhish ? "Phishing" : "Legitimate"}
                        </span>
                      </td>
                      <td style={{ display: "flex", gap: 6 }}>
                        <button type="button" className="pl-btn pl-btn-sm" onClick={() => handleOpen(item)}>
                          Open
                        </button>
                        <button type="button" className="pl-btn pl-btn-danger pl-btn-sm" onClick={() => handleDelete(item.id)}>
                          Delete
                        </button>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
