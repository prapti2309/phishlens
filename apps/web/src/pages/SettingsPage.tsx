import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { authClient } from "../lib/authClient";
import { useTheme, type ThemeMode } from "../lib/theme";

export function SettingsPage() {
  const navigate = useNavigate();
  const { mode, setMode } = useTheme();
  const { data: session } = authClient.useSession();
  const user = session?.user;
  const modes: ThemeMode[] = ["Dark", "Light", "System"];

  const [defaultTab, setDefaultTab] = useState<string>(
    () => localStorage.getItem("phishlens_default_tab") || "text"
  );
  const [prefSaved, setPrefSaved] = useState(false);

  const handleDefaultTabChange = (next: string) => {
    setDefaultTab(next);
    localStorage.setItem("phishlens_default_tab", next);
    setPrefSaved(true);
    setTimeout(() => setPrefSaved(false), 2000);
  };

  const handleLogout = async () => {
    try {
      await authClient.signOut();
    } finally {
      navigate("/login");
    }
  };

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
      <div className="pl-page-header" style={{ marginBottom: 4 }}>
        <div>
          <h1 className="pl-page-title">Settings</h1>
          <p className="pl-page-sub">Manage appearance, preferences, and account security.</p>
        </div>
      </div>

      {/* A. Profile Settings */}
      <div className="pl-card">
        <h2 className="pl-card-title">Profile Settings</h2>
        <div className="pl-grid-2">
          <div className="pl-well">
            <div className="pl-label">Display Name</div>
            <div style={{ fontWeight: 600 }}>{user?.name || "Demo User"}</div>
          </div>
          <div className="pl-well">
            <div className="pl-label">Registered Email</div>
            <div style={{ fontWeight: 600 }}>{user?.email || "Not signed in (Demo Mode)"}</div>
          </div>
        </div>
        <div style={{ marginTop: 12, fontSize: 12, color: "var(--muted)" }}>
          Profile editing is not exposed by the current backend; manage account lifecycle in{" "}
          <button
            type="button"
            onClick={() => navigate("/account")}
            style={{ background: "none", border: "none", color: "var(--accent)", cursor: "pointer", padding: 0, fontSize: 12 }}
          >
            Account Settings
          </button>.
        </div>
      </div>

      {/* B. Appearance */}
      <div className="pl-card">
        <h2 className="pl-card-title">Appearance</h2>
        <p style={{ margin: "0 0 12px", fontSize: 12, color: "var(--muted)" }}>
          Choose your preferred colour theme. Saved automatically in your browser.
        </p>
        <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
          {modes.map((m) => (
            <button
              key={m}
              type="button"
              className={`pl-btn ${mode === m ? "pl-btn-primary" : ""}`}
              onClick={() => setMode(m)}
            >
              {m}
            </button>
          ))}
        </div>
      </div>

      {/* C. Security & Account */}
      <div className="pl-card">
        <h2 className="pl-card-title">Security &amp; Account</h2>
        <div style={{ display: "flex", gap: 10, flexWrap: "wrap", alignItems: "center" }}>
          <button type="button" className="pl-btn" onClick={() => navigate("/account")}>
            Password &amp; Account Management
          </button>
          {user ? (
            <button type="button" className="pl-btn pl-btn-danger" onClick={handleLogout}>
              Log out
            </button>
          ) : (
            <button type="button" className="pl-btn pl-btn-primary" onClick={() => navigate("/login")}>
              Sign in
            </button>
          )}
        </div>
      </div>

      {/* D. Application Preferences */}
      <div className="pl-card">
        <h2 className="pl-card-title">Application Preferences</h2>
        <label className="pl-label" htmlFor="default-tab-select">Default Analysis Centre tab</label>
        <select
          id="default-tab-select"
          className="pl-select"
          style={{ maxWidth: 280 }}
          value={defaultTab}
          onChange={(e) => handleDefaultTabChange(e.target.value)}
        >
          <option value="text">Text Analysis</option>
          <option value="email">Email (.eml)</option>
          <option value="qr">QR Code</option>
        </select>
        {prefSaved && (
          <div style={{ marginTop: 8, fontSize: 12, color: "var(--safe)" }}>
            Preference saved.
          </div>
        )}
      </div>

      {/* E. About PhishLens */}
      <div className="pl-card">
        <h2 className="pl-card-title">About PhishLens</h2>
        <div className="pl-well" style={{ display: "flex", flexDirection: "column", gap: 4, fontSize: 12, color: "var(--muted)", marginBottom: 12 }}>
          <div><strong style={{ color: "var(--text)" }}>Application Version:</strong> 0.1.0 (Staging)</div>
          <div><strong style={{ color: "var(--text)" }}>ML Model:</strong> TF-IDF + Logistic Regression v2.0.0 (Threshold 0.55)</div>
          <div><strong style={{ color: "var(--text)" }}>Privacy:</strong> No external LLM APIs; authenticated records scoped to your session.</div>
        </div>
        <button type="button" className="pl-btn" onClick={() => navigate("/help")}>
          Open Help &amp; About PhishLens
        </button>
      </div>
    </div>
  );
}
