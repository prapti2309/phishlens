import { useEffect, useState } from "react";
import { apiUrl } from "../lib/api";

interface ReportItem {
  id: string;
  title?: string;
  filename?: string;
  created_at?: string;
}

export function ReportsPage() {
  const [reports, setReports] = useState<ReportItem[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetch(apiUrl("/api/v1/reports"), { credentials: "include" })
      .then((r) => (r.ok ? r.json() : { items: [] }))
      .then((data) => {
        setReports(Array.isArray(data?.items) ? data.items : Array.isArray(data) ? data : []);
      })
      .catch(() => setReports([]))
      .finally(() => setLoading(false));
  }, []);

  const handleDelete = async (id: string) => {
    const res = await fetch(apiUrl(`/api/v1/reports/${id}`), {
      method: "DELETE",
      credentials: "include",
    });
    if (res.ok) {
      setReports((prev) => prev.filter((r) => r.id !== id));
    }
  };

  return (
    <div>
      <div className="pl-page-header">
        <div>
          <h1 className="pl-page-title">Security Reports</h1>
          <p className="pl-page-sub">Download or manage exported PDF threat investigation reports.</p>
        </div>
      </div>

      <div className="pl-card">
        {loading ? (
          <div style={{ color: "var(--muted)" }}>Loading reports...</div>
        ) : reports.length === 0 ? (
          <div className="pl-well" style={{ color: "var(--muted)" }}>
            No generated PDF reports yet.
          </div>
        ) : (
          <div className="pl-table-wrap">
            <table className="pl-table">
              <thead>
                <tr>
                  <th>Report</th>
                  <th>Created</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {reports.map((r) => (
                  <tr key={r.id}>
                    <td>{r.title || r.filename || `Report ${r.id}`}</td>
                    <td style={{ color: "var(--muted)" }}>
                      {r.created_at ? new Date(r.created_at).toLocaleDateString() : "—"}
                    </td>
                    <td style={{ display: "flex", gap: 8 }}>
                      <a
                        href={apiUrl(`/api/v1/reports/${r.id}/download`)}
                        className="pl-btn pl-btn-sm"
                        target="_blank"
                        rel="noreferrer"
                      >
                        Download
                      </a>
                      <button type="button" className="pl-btn pl-btn-danger pl-btn-sm" onClick={() => handleDelete(r.id)}>
                        Delete
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
