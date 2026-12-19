import { useState, type FormEvent } from "react";
import { authClient } from "../lib/authClient";

interface SignupPageProps {
  onSuccess: () => void;
  onGoLogin: () => void;
  onVerifyNeeded: (email: string) => void;
}

export function SignupPage({ onSuccess, onGoLogin, onVerifyNeeded }: SignupPageProps) {
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setError(null);
    if (password.length < 8) {
      setError("Password must be at least 8 characters.");
      return;
    }
    setLoading(true);
    try {
      const res = await authClient.signUp.email({ name: name || email.split("@")[0], email, password });
      if (res.error) {
        setError(res.error.message || "Unable to create account.");
      } else {
        onVerifyNeeded(email);
        onSuccess();
      }
    } catch {
      setError("Unable to reach authentication service.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="pl-auth-split">
      <div className="pl-auth-left">
        <div className="pl-brand" style={{ padding: 0 }}>
          <div className="pl-brand-badge" aria-hidden="true">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2">
              <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z" />
            </svg>
          </div>
          <span className="pl-brand-name">PhishLens</span>
        </div>

        <div style={{ maxWidth: 380, width: "100%", margin: "0 auto" }}>
          <h1 className="pl-page-title" style={{ marginBottom: 6 }}>Create account</h1>
          <p className="pl-page-sub" style={{ marginBottom: 24 }}>
            Start saving your phishing analyses and security reports.
          </p>

          {error && (
            <div className="pl-alert pl-alert-danger" style={{ marginBottom: 16 }}>
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit} style={{ display: "flex", flexDirection: "column", gap: 14 }}>
            <div>
              <label className="pl-label" htmlFor="signup-name">Full name</label>
              <input
                id="signup-name"
                type="text"
                className="pl-input"
                placeholder="Elena Vance"
                value={name}
                onChange={(e) => setName(e.target.value)}
              />
            </div>

            <div>
              <label className="pl-label" htmlFor="signup-email">Email</label>
              <input
                id="signup-email"
                type="email"
                className="pl-input"
                placeholder="you@company.com"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
              />
            </div>

            <div>
              <label className="pl-label" htmlFor="signup-password">Password</label>
              <input
                id="signup-password"
                type="password"
                className="pl-input"
                placeholder="Minimum 8 characters"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
              />
            </div>

            <button type="submit" className="pl-btn pl-btn-primary" disabled={loading} style={{ width: "100%", marginTop: 4 }}>
              {loading ? "Creating account..." : "Create account"}
            </button>
          </form>

          <p style={{ marginTop: 16, textAlign: "center", fontSize: 12, color: "var(--muted)" }}>
            Already have an account?{" "}
            <button
              type="button"
              onClick={onGoLogin}
              style={{ background: "none", border: "none", color: "var(--accent)", fontSize: 12, cursor: "pointer", padding: 0 }}
            >
              Sign in
            </button>
          </p>
        </div>

        <div style={{ fontSize: 12, color: "var(--muted)" }}>
          PhishLens · Explainable AI Threat Detection
        </div>
      </div>

      <div className="pl-auth-right">
        <div style={{ maxWidth: 420 }}>
          <span className="pl-badge pl-badge-neutral" style={{ marginBottom: 16 }}>Zero-Trust Isolation</span>
          <h2 style={{ fontSize: 28, fontWeight: 700, margin: "0 0 12px", letterSpacing: "-0.02em" }}>
            Private by architecture.
          </h2>
          <p style={{ color: "var(--muted)", fontSize: 14, lineHeight: 1.6, margin: 0 }}>
            Every analysis record and PDF report is strictly scoped to your authenticated session. No third-party LLM APIs ever see your messages.
          </p>
        </div>
      </div>
    </div>
  );
}
