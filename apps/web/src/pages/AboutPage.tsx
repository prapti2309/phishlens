import { useState, type FormEvent } from "react";

const FAQS = [
  {
    q: "How does PhishLens calculate the threat score?",
    a: "PhishLens combines the local TF-IDF + Logistic Regression text probability with independent static URL and email header heuristics.",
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
    <div style={{ display: "flex", flexDirection: "column", gap: 20 }}>
      {/* 1. Hero & 2. Problem Solved */}
      <div className="pl-card">
        <span className="pl-badge pl-badge-neutral" style={{ marginBottom: 10 }}>Explainable AI Threat Detection</span>
        <h1 className="pl-page-title" style={{ marginBottom: 8 }}>About PhishLens</h1>
        <p style={{ margin: 0, color: "var(--muted)", fontSize: 14, maxWidth: 760, lineHeight: 1.6 }}>
          PhishLens helps users and security analysts inspect suspicious SMS messages, emails (<code>.eml</code>), and QR code payloads before clicking links. Instead of opaque black-box verdicts, it pairs a locally trained machine learning classifier with transparent URL heuristics and token-level explanations.
        </p>
      </div>

      {/* 3. Detection Pipeline & 4. TF-IDF + Logistic Regression */}
      <div className="pl-grid-2">
        <div className="pl-card">
          <h2 className="pl-card-title">How the detection pipeline works</h2>
          <ol style={{ margin: 0, paddingLeft: 18, color: "var(--muted)", display: "flex", flexDirection: "column", gap: 6 }}>
            <li>Input text, email headers/body, or decoded QR payload is normalised and validated.</li>
            <li>The local scikit-learn pipeline scores the text using TF-IDF + Logistic Regression (<code>v2.0.0</code>, threshold <code>0.55</code>).</li>
            <li>URLs are extracted and inspected with static heuristics without ever opening or fetching external links.</li>
            <li>Signals are combined into an explainable 0–100 threat score with recommended next steps.</li>
          </ol>
        </div>

        <div className="pl-card">
          <h2 className="pl-card-title">TF-IDF &amp; Logistic Regression methodology</h2>
          <p style={{ margin: "0 0 10px", color: "var(--muted)", lineHeight: 1.6 }}>
            Messages are vectorised with word and character n-gram TF-IDF features and classified by a Logistic Regression model trained on 73,078 deduplicated samples.
          </p>
          <div className="pl-well" style={{ fontSize: 12, color: "var(--muted)" }}>
            Because Logistic Regression is linear in feature space, each token&apos;s coefficient directly explains why a message leaned toward phishing or legitimate.
          </div>
        </div>
      </div>

      {/* 5. Static URL Heuristics & 6. Explainable Signals */}
      <div className="pl-grid-2">
        <div className="pl-card">
          <h2 className="pl-card-title">Static URL heuristic checks</h2>
          <ul style={{ margin: 0, paddingLeft: 18, color: "var(--muted)", display: "flex", flexDirection: "column", gap: 6 }}>
            <li>Detects raw IP-address hostnames and non-standard ports.</li>
            <li>Flags known URL shorteners and suspicious domain/subdomain patterns.</li>
            <li>Inspects URL structure statically — submitted links are never visited or executed.</li>
          </ul>
        </div>

        <div className="pl-card">
          <h2 className="pl-card-title">Explainable detection signals</h2>
          <p style={{ margin: 0, color: "var(--muted)", lineHeight: 1.6 }}>
            Every prediction separates ML text evidence (top positive and negative TF-IDF token contributions) from deterministic URL and email-header checks so analysts can verify the reasoning.
          </p>
        </div>
      </div>

      {/* 7. Risk Score Interpretation */}
      <div className="pl-grid-3">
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

      {/* 8. Tech Stack & 9. Architecture & 10. Privacy & 11. Limitations */}
      <div className="pl-grid-2">
        <div className="pl-card">
          <h2 className="pl-card-title">Technology stack &amp; architecture</h2>
          <div className="pl-well" style={{ display: "flex", flexDirection: "column", gap: 6, fontSize: 12, color: "var(--muted)" }}>
            <div><strong style={{ color: "var(--text)" }}>Frontend:</strong> React 19, TypeScript, Vite, React Router</div>
            <div><strong style={{ color: "var(--text)" }}>API &amp; Auth:</strong> Cloudflare Workers, Hono, Better Auth, D1, KV</div>
            <div><strong style={{ color: "var(--text)" }}>ML Inference:</strong> Python, FastAPI, scikit-learn (<code>v2.0.0</code>)</div>
          </div>
        </div>

        <div className="pl-card">
          <h2 className="pl-card-title">Privacy, data handling &amp; limitations</h2>
          <p style={{ margin: "0 0 8px", color: "var(--muted)", fontSize: 12, lineHeight: 1.6 }}>
            Authenticated analyses are scoped to your user session in Cloudflare D1. Anonymous Demo Mode analyses are not saved to persistent history.
          </p>
          <p style={{ margin: 0, color: "var(--muted)", fontSize: 12, lineHeight: 1.6 }}>
            <strong>Disclaimer:</strong> Automated classifications are decision-support signals, not a guarantee of safety. Always verify sensitive requests through official channels.
          </p>
        </div>
      </div>

      {/* FAQ & Demo Support */}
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
