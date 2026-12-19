import { useState, type FormEvent } from "react";
import { authClient } from "../lib/authClient";

interface LoginPageProps {
  onSuccess: () => void;
  onGoSignup: () => void;
  onGoForgot: () => void;
  onDemo: () => void;
}

export function LoginPage({ onSuccess, onGoSignup, onGoForgot, onDemo }: LoginPageProps) {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setError(null);
    setLoading(true);
    try {
      const res = await authClient.signIn.email({ email, password });
      if (res.error) {
        setError(res.error.message || "Invalid email or password.");
      } else {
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
          <h1 className="pl-page-title" style={{ marginBottom: 6 }}>Welcome back</h1>
          <p className="pl-page-sub" style={{ marginBottom: 24 }}>
            Sign in to access your threat analysis workspace.
          </p>

          {error && (
            <div className="pl-alert pl-alert-danger" style={{ marginBottom: 16 }}>
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit} style={{ display: "flex", flexDirection: "column", gap: 14 }}>
            <div>
              <label className="pl-label" htmlFor="login-email">Email</label>
              <input
                id="login-email"
                type="email"
                className="pl-input"
                placeholder="you@company.com"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
              />
            </div>

            <div>
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                <label className="pl-label" htmlFor="login-password">Password</label>
                <button
                  type="button"
                  onClick={onGoForgot}
                  style={{ background: "none", border: "none", color: "var(--accent)", fontSize: 12, cursor: "pointer", padding: 0, marginBottom: 6 }}
                >
                  Forgot password?
                </button>
              </div>
              <input
                id="login-password"
                type="password"
                className="pl-input"
                placeholder="••••••••"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
              />
            </div>

            <button type="submit" className="pl-btn pl-btn-primary" disabled={loading} style={{ width: "100%", marginTop: 4 }}>
              {loading ? "Signing in..." : "Sign in"}
            </button>
          </form>

          <div style={{ marginTop: 16, display: "flex", flexDirection: "column", gap: 10 }}>
            <button type="button" className="pl-btn" onClick={onDemo} style={{ width: "100%" }}>
              Continue in Demo Mode
            </button>
            <p style={{ margin: 0, textAlign: "center", fontSize: 12, color: "var(--muted)" }}>
              Don&apos;t have an account?{" "}
              <button
                type="button"
                onClick={onGoSignup}
                style={{ background: "none", border: "none", color: "var(--accent)", fontSize: 12, cursor: "pointer", padding: 0 }}
              >
                Create account
              </button>
            </p>
          </div>
        </div>

        <div style={{ fontSize: 12, color: "var(--muted)" }}>
          PhishLens · Explainable AI Threat Detection
        </div>
      </div>

      <div className="pl-auth-right">
        <div style={{ maxWidth: 420 }}>
          <span className="pl-badge pl-badge-safe" style={{ marginBottom: 16 }}>Signal Noir Security</span>
          <h2 style={{ fontSize: 28, fontWeight: 700, margin: "0 0 12px", letterSpacing: "-0.02em" }}>
            See the threat before you trust it.
          </h2>
          <p style={{ color: "var(--muted)", fontSize: 14, lineHeight: 1.6, margin: "0 0 24px" }}>
            Inspect suspicious messages, `.eml` headers, and QR payloads with transparent ML feature weights and URL heuristics.
          </p>
          <div className="pl-well" style={{ display: "flex", flexDirection: "column", gap: 8 }}>
            <div style={{ fontSize: 12, color: "var(--muted)" }}>Production Model</div>
            <div style={{ fontSize: 14, fontWeight: 600 }}>Logistic Regression v2.0.0 · Threshold 0.55</div>
          </div>
        </div>
      </div>
    </div>
  );
}
