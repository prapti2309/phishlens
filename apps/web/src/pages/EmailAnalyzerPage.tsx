import { useState } from "react";
import { MetricCard, PageHeader, RiskBadge } from "../components/ui";
import { apiUrl } from "../lib/api";

interface EmailUrl {
  url: string;
  hostname: string;
  risk_score: number;
  indicators: string[];
}

interface EmailResult {
  subject: string;
  from_display: string;
  from_address: string;
  reply_to: string;
  return_path: string;
  date: string;
  message_id: string;
  received_count: number;
  spf: string;
  dkim: string;
  dmarc: string;
  reply_to_mismatch: boolean;
  warnings: string[];
  attachments: { filename: string; content_type: string; size_bytes: number }[];
  suspicious_phrases: string[];
  urls: EmailUrl[];
  label: string;
  probability: number;
  text_score: number;
  url_score: number | null;
  combined_score: number;
  risk_band: string;
  model_version: string;
  threshold: number;
}

export function EmailAnalyzerPage() {
  const [rawEmail, setRawEmail] = useState("");
  const [result, setResult] = useState<EmailResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const submitForm = async (form: FormData) => {
    setLoading(true);
    setError(null);
    try {
      const res = await fetch(apiUrl("/api/v1/analyze/email"), { method: "POST", body: form });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || data.error || "Email analysis failed.");
      setResult(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Upload failed.");
    } finally {
      setLoading(false);
    }
  };

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    const form = new FormData();
    form.append("file", file);
    await submitForm(form);
  };

  const handleRawAnalyze = async () => {
    if (rawEmail.trim().length < 10) {
      setError("Paste raw email headers/body or upload a .eml file.");
      return;
    }
    const form = new FormData();
    form.append("file", new Blob([rawEmail], { type: "message/rfc822" }), "pasted.eml");
    await submitForm(form);
  };

  return (
    <div>
      <PageHeader
        title="Email Security Investigation"
        subtitle="Inspect .eml files or raw email headers, SPF/DKIM/DMARC evidence, sender identity, and embedded URLs."
      />

      <div className="sn-card">
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: "0.5rem", marginBottom: "0.6rem" }}>
          <strong style={{ fontSize: "0.9rem" }}>Upload .eml or paste raw email</strong>
          <input type="file" accept=".eml" onChange={handleFileUpload} disabled={loading} />
        </div>
        <textarea
          rows={6}
          value={rawEmail}
          onChange={(e) => setRawEmail(e.target.value)}
          placeholder={"From: Support <support@example.com>\nSubject: Urgent: Verify your account\n\nClick http://8.8.8.8/login"}
          style={{ width: "100%", padding: "0.65rem", background: "var(--elevated)", color: "var(--text)", border: "1px solid var(--border)", borderRadius: 6, fontFamily: "inherit" }}
        />
        <div style={{ display: "flex", gap: "0.5rem", marginTop: "0.6rem" }}>
          <button className="sn-btn-primary" onClick={handleRawAnalyze} disabled={loading}>
            {loading ? "Analysing..." : "Analyse Email"}
          </button>
          <button className="sn-btn-secondary" onClick={() => { setRawEmail(""); setResult(null); setError(null); }}>
            Clear
          </button>
        </div>
      </div>

      {error && <div className="sn-card" style={{ borderColor: "var(--danger)", color: "var(--danger)" }}>{error}</div>}

      {result && (
        <div style={{ display: "flex", flexDirection: "column", gap: "0.75rem" }}>
          <div className="sn-card" style={{ marginBottom: 0 }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: "0.5rem" }}>
              <strong style={{ fontSize: "1.1rem" }}>{result.label}</strong>
              <RiskBadge band={result.risk_band} score={result.combined_score} />
            </div>
            <div style={{ color: "var(--muted)", fontSize: "0.82rem", marginTop: "0.35rem" }}>
              ML Probability {(result.probability * 100).toFixed(1)}% · Threshold {result.threshold} · Model v{result.model_version}
            </div>
          </div>

          <div className="sn-grid-3">
            <MetricCard label="SPF (Header)" value={result.spf.toUpperCase()} subtext="Header-reported" />
            <MetricCard label="DKIM (Header)" value={result.dkim.toUpperCase()} subtext="Header-reported" />
            <MetricCard label="DMARC (Header)" value={result.dmarc.toUpperCase()} subtext="Header-reported" />
          </div>

          <div className="sn-card" style={{ marginBottom: 0 }}>
            <div style={{ fontWeight: 600, marginBottom: "0.4rem" }}>Sender & Header Intelligence</div>
            <div style={{ fontSize: "0.85rem", lineHeight: 1.6 }}>
              <div><strong>Subject:</strong> {result.subject || "(none)"}</div>
              <div><strong>From:</strong> {result.from_display} &lt;{result.from_address || "missing"}&gt;</div>
              <div><strong>Reply-To:</strong> {result.reply_to || "(none)"}</div>
              <div><strong>Return-Path:</strong> {result.return_path || "(none)"}</div>
              <div style={{ color: "var(--muted)" }}>Received hops: {result.received_count} · Attachments: {result.attachments.length}</div>
            </div>
            {result.warnings.map((w, i) => (
              <div key={i} style={{ color: "var(--warning)", fontSize: "0.85rem", marginTop: "0.35rem" }}>• {w}</div>
            ))}
          </div>

          {result.urls.length > 0 && (
            <div className="sn-card" style={{ marginBottom: 0 }}>
              <div style={{ fontWeight: 600, marginBottom: "0.4rem" }}>Embedded URLs ({result.urls.length}) — Static Inspection Only</div>
              {result.urls.map((u, i) => (
                <div key={i} style={{ fontSize: "0.85rem", padding: "0.35rem 0", borderTop: i > 0 ? "1px solid var(--border)" : "none" }}>
                  <div style={{ wordBreak: "break-all" }}><strong>{u.url}</strong> · Risk {u.risk_score}/100</div>
                  <div style={{ color: "var(--muted)", fontSize: "0.78rem" }}>Indicators: {u.indicators.join(", ") || "None"}</div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
