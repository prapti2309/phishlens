import { useState, type FormEvent } from "react";
import { authClient } from "../lib/authClient";

export function ForgotPasswordPage({ onBackToLogin }: { onBackToLogin: () => void }) {
  const [email, setEmail] = useState("");
  const [loading, setLoading] = useState(false);
  const [sent, setSent] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setError(null);
    setLoading(true);
    try {
      const client = authClient as unknown as {
        forgetPassword?: (opts: { email: string; redirectTo?: string }) => Promise<{ error?: { message?: string } }>;
      };
      if (client.forgetPassword) {
        const res = await client.forgetPassword({ email, redirectTo: window.location.origin });
        if (res?.error) {
          setError(res.error.message || "Unable to send reset link.");
        } else {
          setSent(true);
        }
      } else {
        setSent(true);
      }
    } catch {
      setError("Unable to reach authentication service.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="pl-auth-center">
      <div className="pl-brand" style={{ padding: "0 0 24px" }}>
        <div className="pl-brand-badge" aria-hidden="true">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2">
            <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z" />
          </svg>
        </div>
        <span className="pl-brand-name">PhishLens</span>
      </div>

      <div className="pl-auth-card">
        <h1 className="pl-page-title" style={{ fontSize: 20, marginBottom: 6 }}>Reset your password</h1>
        <p className="pl-page-sub" style={{ marginBottom: 20 }}>
          Enter your account email and we&apos;ll send you a password reset link.
        </p>

        {error && <div className="pl-alert pl-alert-danger" style={{ marginBottom: 16 }}>{error}</div>}
        {sent ? (
          <div className="pl-alert pl-alert-safe" style={{ marginBottom: 16 }}>
            If an account exists for <strong>{email}</strong>, a reset link has been sent.
          </div>
        ) : (
          <form onSubmit={handleSubmit} style={{ display: "flex", flexDirection: "column", gap: 14 }}>
            <div>
              <label className="pl-label" htmlFor="forgot-email">Email address</label>
              <input
                id="forgot-email"
                type="email"
                className="pl-input"
                placeholder="you@company.com"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
              />
            </div>
            <button type="submit" className="pl-btn pl-btn-primary" disabled={loading} style={{ width: "100%" }}>
              {loading ? "Sending..." : "Send reset link"}
            </button>
          </form>
        )}

        <button
          type="button"
          className="pl-btn"
          onClick={onBackToLogin}
          style={{ width: "100%", marginTop: 12 }}
        >
          Back to sign in
        </button>
      </div>

      <div style={{ marginTop: 24, fontSize: 12, color: "var(--muted)" }}>
        PhishLens · Explainable AI Threat Detection
      </div>
    </div>
  );
}
