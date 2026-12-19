import { useState } from "react";
import { apiUrl } from "../lib/api";

interface QRPayload {
  payload: string;
  has_url: boolean;
  label?: string;
  combined_score?: number;
  risk_band?: string;
}

export function QRScannerPage() {
  const [payloads, setPayloads] = useState<QRPayload[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const handleUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setLoading(true);
    setError(null);
    const form = new FormData();
    form.append("file", file);
    try {
      const res = await fetch(apiUrl("/api/v1/analyze/qr"), { method: "POST", body: form });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || data.error || "QR scan failed.");
      setPayloads(data.payloads || []);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Upload failed.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <h2 style={{ margin: "0 0 0.25rem 0" }}>QR Code Scanner</h2>
      <p style={{ color: "var(--muted)", marginTop: 0 }}>
        Upload a QR image (PNG, JPG, WEBP) to decode and inspect its payload safely.
      </p>
      <input type="file" accept=".png,.jpg,.jpeg,.webp" onChange={handleUpload} disabled={loading} />
      {loading && <div className="sn-card" style={{ marginTop: "1rem" }}>Decoding QR...</div>}
      {error && <div className="sn-card" style={{ marginTop: "1rem", color: "var(--danger)" }}>{error}</div>}
      {payloads.map((p, idx) => (
        <div key={idx} className="sn-card" style={{ marginTop: "1rem" }}>
          <div style={{ wordBreak: "break-all" }}><strong>Payload:</strong> {p.payload}</div>
          {p.has_url && (
            <div style={{ color: "var(--muted)", fontSize: "0.85rem", marginTop: "0.3rem" }}>
              {p.label} · {p.risk_band} ({p.combined_score}/100)
            </div>
          )}
        </div>
      ))}
    </div>
  );
}
