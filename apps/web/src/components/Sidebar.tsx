export type PageId = "dashboard" | "analyse" | "email" | "qr" | "history" | "analytics" | "insights" | "settings" | "about" | "login" | "signup" | "account";

interface SidebarProps {
  active: PageId;
  onNavigate: (page: PageId) => void;
}

const NAV_ITEMS: { id: PageId; label: string }[] = [
  { id: "dashboard", label: "Overview" },
  { id: "analyse", label: "Analyse" },
  { id: "email", label: "Email Analyzer" },
  { id: "qr", label: "QR Scanner" },
  { id: "history", label: "History" },
  { id: "analytics", label: "Threat Analytics" },
  { id: "insights", label: "Model Insights" },
  { id: "settings", label: "Settings" },
  { id: "about", label: "About" },
  { id: "account", label: "Account" },
  { id: "login", label: "Login" },
];

export function Sidebar({ active, onNavigate }: SidebarProps) {
  return (
    <aside className="sn-sidebar">
      <div style={{ marginBottom: "1rem", paddingBottom: "0.75rem", borderBottom: "1px solid var(--border)" }}>
        <div style={{ fontSize: "1.15rem", fontWeight: 700 }}>
          Phish<span style={{ color: "var(--accent)" }}>Lens</span>
        </div>
        <div style={{ fontSize: "0.75rem", color: "var(--muted)" }}>Explainable Threat Detection</div>
      </div>
      {NAV_ITEMS.map((item) => (
        <button
          key={item.id}
          className={`sn-nav-btn ${active === item.id ? "active" : ""}`}
          onClick={() => onNavigate(item.id)}
        >
          {item.label}
        </button>
      ))}
    </aside>
  );
}
