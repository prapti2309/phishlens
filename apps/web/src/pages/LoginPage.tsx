import { useState } from "react";
import { authClient } from "../lib/authClient";

export function LoginPage({ onSuccess, onGoSignup }: { onSuccess: () => void; onGoSignup: () => void }) {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    const { error: authErr } = await authClient.signIn.email({ email, password });
    setLoading(false);
    if (authErr) {
      setError(authErr.message || "Invalid credentials.");
      return;
    }
    onSuccess();
  };

  return (
    <div style={{ maxWidth: 420 }}>
      <h2 style={{ margin: "0 0 0.25rem 0" }}>Sign in</h2>
      <p style={{ color: "var(--muted)", marginTop: 0 }}>Access your private PhishLens workspace.</p>
      <form onSubmit={handleSubmit} className="sn-card" style={{ display: "flex", flexDirection: "column", gap: "0.75rem" }}>
        <input
          type="email"
          required
          placeholder="Email address"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          style={{ padding: "0.6rem", background: "var(--elevated)", color: "var(--text)", border: "1px solid var(--border)", borderRadius: 6 }}
        />
        <input
          type="password"
          required
          placeholder="Password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          style={{ padding: "0.6rem", background: "var(--elevated)", color: "var(--text)", border: "1px solid var(--border)", borderRadius: 6 }}
        />
        {error && <div style={{ color: "var(--danger)", fontSize: "0.85rem" }}>{error}</div>}
        <button type="submit" className="sn-btn-primary" disabled={loading}>
          {loading ? "Signing in..." : "Sign in"}
        </button>
      </form>
      <button className="sn-btn-secondary" onClick={onGoSignup}>Create an account</button>
    </div>
  );
}
