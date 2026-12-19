import { useState, type FormEvent } from "react";

const FAQS = [
  {
    q: "How does PhishLens calculate the threat score?",
    a: "PhishLens combines the local TF-IDF + Logistic Regression text probability with independent URL and header heuristics.",
  },
  {
    q: "Are my messages sent to external LLM APIs?",
    a: "No. All classification runs locally on the PhishLens Python inference service without paid or external LLM APIs.",
  },
  {
    q: "What is Demo Mode?",
    a: "Demo Mode lets you test message, email, and QR analysis without signing in. Results are not saved to persistent history.",
  },
];

export function AboutPage() {
  const [openIdx, setOpenIdx] = useState<number | null>(0);
  const [subject, setSubject] = useState("");
  const [message, setMessage] = useState("");
  const [submitted, setSubmitted] = useState(false);

  const handleSupportSubmit = (e: FormEvent) => {
    e.preventDefault();
    if (!subject.trim() || !message.trim()) return;
    setSubmitted(true);
    setSubject("");
    setMessage("");
  };

  return (
    <div>
      <div className="pl-page-header">
        <div>
          <h1 className="pl-page-title">Help &amp; Support</h1>
          <p className="pl-page-sub">Understand risk bands, review common questions, or contact support.</p>
        </div>
      </div>

      <div className="pl-grid-3" style={{ marginBottom: 20 }}>
        <div className="pl-card">
          <span className="pl-badge pl-badge-safe" style={{ marginBottom: 10 }}>0 – 29 · Low Risk</span>
          <div style={{ fontWeight: 600, marginBottom: 4 }}>Likely Legitimate</div>
          <div style={{ color: "var(--muted)", fontSize: 12 }}>No strong phishing indicators detected.</div>
        </div>
        <div className="pl-card">
          <span className="pl-badge pl-badge-warn" style={{ marginBottom: 10 }}>30 – 59 · Medium Risk</span>
          <div style={{ fontWeight: 600, marginBottom: 4 }}>Suspicious</div>
          <div style={{ color: "var(--muted)", fontSize: 12 }}>Verify sender identity before clicking links.</div>
        </div>
        <div className="pl-card">
          <span className="pl-badge pl-badge-danger" style={{ marginBottom: 10 }}>60 – 100 · High Risk</span>
          <div style={{ fontWeight: 600, marginBottom: 4 }}>Likely Phishing</div>
          <div style={{ color: "var(--muted)", fontSize: 12 }}>Do not click links, reply, or share credentials.</div>
        </div>
      </div>

      <div className="pl-grid-2">
        <div className="pl-card">
          <h2 className="pl-card-title">Frequently asked questions</h2>
          <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
            {FAQS.map((item, idx) => (
              <div key={idx} className="pl-well">
                <button
                  type="button"
                  onClick={() => setOpenIdx(openIdx === idx ? null : idx)}
                  style={{
                    width: "100%",
                    textAlign: "left",
                    background: "none",
                    border: "none",
                    color: "var(--text)",
                    fontWeight: 600,
                    fontSize: 13,
                    cursor: "pointer",
                    padding: 0,
                  }}
                >
                  {item.q}
                </button>
                {openIdx === idx && (
                  <p style={{ margin: "8px 0 0", color: "var(--muted)", fontSize: 12 }}>{item.a}</p>
                )}
              </div>
            ))}
          </div>
        </div>

        <div className="pl-card">
          <h2 className="pl-card-title">Contact support (Demo Preview)</h2>
          {submitted && (
            <div className="pl-alert pl-alert-warn" style={{ marginBottom: 12 }}>
              Demo preview: no backend support ticket endpoint is configured.
            </div>
          )}
          <form onSubmit={handleSupportSubmit} style={{ display: "flex", flexDirection: "column", gap: 12 }}>
            <div>
              <label className="pl-label" htmlFor="sup-subject">Subject</label>
              <input
                id="sup-subject"
                type="text"
                className="pl-input"
                placeholder="How can we help?"
                value={subject}
                onChange={(e) => setSubject(e.target.value)}
                required
              />
            </div>
            <div>
              <label className="pl-label" htmlFor="sup-msg">Message</label>
              <textarea
                id="sup-msg"
                className="pl-textarea"
                style={{ minHeight: 100 }}
                placeholder="Describe your question or issue..."
                value={message}
                onChange={(e) => setMessage(e.target.value)}
                required
              />
            </div>
            <button type="submit" className="pl-btn pl-btn-primary">
              Send message
            </button>
          </form>
        </div>
      </div>
    </div>
  );
}
