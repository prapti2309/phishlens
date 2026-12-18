import { useState } from "react";
import { authClient } from "../lib/authClient";

export function SignupPage({ onSuccess, onGoLogin }: { onSuccess: () => void; onGoLogin: () => void }) {
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (password.length < 8) {
      setError("Password must be at least 8 characters.");
      return;
    }
    setLoading(true);
    setError(null);
    const { error: authErr } = await authClient.signUp.email({ name: name || email.split("@")[0], email, password });
    setLoading(false);
    if (authErr) {
      setError(authErr.message || "Registration failed.");
      return;
    }
    onSuccess();
  };

  return (
    <div style={{ maxWidth: 420 }}>
      <h2 style={{ margin: "0 0 0.25rem 0" }}>Create account</h2>
      <p style={{ color: "var(--muted)", marginTop: 0 }}>Register for a PhishLens account.</p>
      <form onSubmit={handleSubmit} className="sn-card" style={{ display: "flex", flexDirection: "column", gap: "0.75rem" }}>
        <input
          type="text"
          placeholder="Name"
          value={name}
          onChange={(e) => setName(e.target.value)}
          style={{ padding: "0.6rem", background: "var(--elevated)", color: "var(--text)", border: "1px solid var(--border)", borderRadius: 6 }}
        />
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
          placeholder="Password (min 8 chars)"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          style={{ padding: "0.6rem", background: "var(--elevated)", color: "var(--text)", border: "1px solid var(--border)", borderRadius: 6 }}
        />
        {error && <div style={{ color: "var(--danger)", fontSize: "0.85rem" }}>{error}</div>}
        <button type="submit" className="sn-btn-primary" disabled={loading}>
          {loading ? "Creating account..." : "Create account"}
        </button>
      </form>
      <button className="sn-btn-secondary" onClick={onGoLogin}>Already have an account? Sign in</button>
    </div>
  );
}
