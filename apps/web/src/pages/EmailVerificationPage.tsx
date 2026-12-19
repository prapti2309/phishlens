import { useState } from "react";
import { authClient } from "../lib/authClient";

export function EmailVerificationPage({
  email,
  onBackToLogin,
}: {
  email: string;
  onBackToLogin: () => void;
}) {
  const [resent, setResent] = useState(false);
  const [loading, setLoading] = useState(false);

  const handleResend = async () => {
    setLoading(true);
    try {
      const client = authClient as unknown as {
        sendVerificationEmail?: (opts: { email: string }) => Promise<unknown>;
      };
      if (client.sendVerificationEmail && email) {
        await client.sendVerificationEmail({ email });
      }
      setResent(true);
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
        <h1 className="pl-page-title" style={{ fontSize: 20, marginBottom: 6 }}>Verify your email</h1>
        <p className="pl-page-sub" style={{ marginBottom: 20 }}>
          We sent a verification link to <strong>{email || "your email address"}</strong>.
        </p>

        {resent && (
          <div className="pl-alert pl-alert-safe" style={{ marginBottom: 16 }}>
            Verification email resent.
          </div>
        )}

        <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
          <button type="button" className="pl-btn pl-btn-primary" onClick={handleResend} disabled={loading}>
            {loading ? "Resending..." : "Resend verification email"}
          </button>
          <button type="button" className="pl-btn" onClick={onBackToLogin}>
            Back to sign in
          </button>
        </div>
      </div>

      <div style={{ marginTop: 24, fontSize: 12, color: "var(--muted)" }}>
        PhishLens · Explainable AI Threat Detection
      </div>
    </div>
  );
}
