import { useState, type FormEvent } from "react";
import { AnalysisResultView, type AnalysisResultData } from "../components/AnalysisResultView";
import { FileDropzone } from "../components/FileDropzone";
import { apiUrl } from "../lib/api";
import { authClient } from "../lib/authClient";

type AnalysisTab = "text" | "email" | "qr";

export function AnalysePage() {
  const { data: session } = authClient.useSession();
  const [tab, setTab] = useState<AnalysisTab>(() => {
    const saved = localStorage.getItem("phishlens_default_tab");
    return saved === "email" || saved === "qr" ? saved : "text";
  });
  const [text, setText] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<AnalysisResultData | null>(null);

  const handleAnalyzeText = async (e: FormEvent) => {
    e.preventDefault();
    if (!text.trim()) return;
    setLoading(true);
    setError(null);
    try {
      const res = await fetch(apiUrl("/api/v1/analyze/text"), {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        credentials: "include",
        body: JSON.stringify({ text }),
      });
      const data = await res.json();
      if (!res.ok) {
        setError(data?.error || "Analysis failed.");
      } else {
        setResult(data);
      }
    } catch {
      setError("Unable to reach analysis API.");
    } finally {
      setLoading(false);
    }
  };

  const handleAnalyzeFile = async (e: FormEvent) => {
    e.preventDefault();
    if (!file) return;
    setLoading(true);
    setError(null);
    try {
      const form = new FormData();
      form.append("file", file);
      const endpoint = tab === "email" ? "/api/v1/analyze/email" : "/api/v1/analyze/qr";
      const res = await fetch(apiUrl(endpoint), {
        method: "POST",
        credentials: "include",
        body: form,
      });
      const data = await res.json();
      if (!res.ok) {
        setError(data?.error || "File analysis failed.");
      } else {
        setResult(data);
      }
    } catch {
      setError("Unable to reach analysis API.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <div className="pl-page-header">
        <div>
          <h1 className="pl-page-title">Analysis Centre</h1>
          <p className="pl-page-sub">Inspect suspicious messages, emails, and QR codes with explainable ML.</p>
        </div>
      </div>

      {!session?.user && (
        <div className="pl-alert pl-alert-warn" style={{ marginBottom: 16 }}>
          <strong>Demo Mode:</strong> You can run analyses anonymously, but results are not saved to persistent history.
        </div>
      )}

      <div className="pl-card" style={{ marginBottom: 20 }}>
        <div style={{ marginBottom: 16 }}>
          <div className="pl-tabs" role="tablist">
            <button
              type="button"
              role="tab"
              aria-selected={tab === "text"}
              className={`pl-tab ${tab === "text" ? "active" : ""}`}
              onClick={() => { setTab("text"); setError(null); }}
            >
              Text Analysis
            </button>
            <button
              type="button"
              role="tab"
              aria-selected={tab === "email"}
              className={`pl-tab ${tab === "email" ? "active" : ""}`}
              onClick={() => { setTab("email"); setError(null); setFile(null); }}
            >
              Email (.eml)
            </button>
            <button
              type="button"
              role="tab"
              aria-selected={tab === "qr"}
              className={`pl-tab ${tab === "qr" ? "active" : ""}`}
              onClick={() => { setTab("qr"); setError(null); setFile(null); }}
            >
              QR Code
            </button>
          </div>
        </div>

        {error && <div className="pl-alert pl-alert-danger" style={{ marginBottom: 14 }}>{error}</div>}

        {tab === "text" ? (
          <form onSubmit={handleAnalyzeText}>
            <label className="pl-label" htmlFor="analyse-text">Suspicious message</label>
            <textarea
              id="analyse-text"
              className="pl-textarea"
              placeholder="Paste SMS, email body, or chat message..."
              maxLength={10000}
              value={text}
              onChange={(e) => setText(e.target.value)}
            />
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginTop: 10 }}>
              <span style={{ fontSize: 12, color: "var(--muted)" }}>{text.length} / 10,000 characters</span>
              <div style={{ display: "flex", gap: 8 }}>
                <button type="button" className="pl-btn" onClick={() => { setText(""); setResult(null); setError(null); }}>
                  Clear
                </button>
                <button type="submit" className="pl-btn pl-btn-primary" disabled={loading || !text.trim()}>
                  {loading ? "Analysing..." : "Analyse Message"}
                </button>
              </div>
            </div>
          </form>
        ) : (
          <form onSubmit={handleAnalyzeFile}>
            <FileDropzone
              id="analyse-file"
              accept={tab === "email" ? ".eml,message/rfc822" : "image/png,image/jpeg,image/webp"}
              label={tab === "email" ? "Upload .eml file" : "Upload QR code image"}
              hint={tab === "email" ? "Accepted: .eml (RFC 822) · Max 5 MB" : "Accepted: PNG, JPG, WebP · Max 5 MB"}
              file={file}
              onFileChange={setFile}
              disabled={loading}
            />
            <div style={{ display: "flex", justifyContent: "flex-end", gap: 8, marginTop: 12 }}>
              <button type="submit" className="pl-btn pl-btn-primary" disabled={loading || !file}>
                {loading ? "Analysing..." : tab === "email" ? "Analyse Email" : "Scan QR Code"}
              </button>
            </div>
          </form>
        )}
      </div>

      {result && <AnalysisResultView result={result} />}
    </div>
  );
}
