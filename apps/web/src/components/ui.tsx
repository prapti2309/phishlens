export function PageHeader({ title, subtitle }: { title: string; subtitle?: string }) {
  return (
    <div style={{ marginBottom: "1.25rem" }}>
      <h2 style={{ margin: "0 0 0.25rem 0", fontSize: "1.4rem", fontWeight: 700, letterSpacing: "-0.02em" }}>
        {title}
      </h2>
      {subtitle && <p style={{ color: "var(--muted)", margin: 0, fontSize: "0.9rem" }}>{subtitle}</p>}
    </div>
  );
}

export function MetricCard({ label, value, subtext }: { label: string; value: string; subtext?: string }) {
  return (
    <div className="sn-card" style={{ marginBottom: 0 }}>
      <div style={{ color: "var(--muted)", fontSize: "0.8rem" }}>{label}</div>
      <div style={{ fontSize: "1.35rem", fontWeight: 600, marginTop: "0.25rem" }}>{value}</div>
      {subtext && <div style={{ color: "var(--muted)", fontSize: "0.75rem", marginTop: "0.2rem" }}>{subtext}</div>}
    </div>
  );
}

export function RiskBadge({ band, score }: { band: string; score?: number }) {
  const cls =
    band === "High risk" ? "sn-badge sn-badge-high" : band === "Caution" ? "sn-badge sn-badge-caution" : "sn-badge sn-badge-low";
  return (
    <span className={cls}>
      {band}
      {score !== undefined ? ` · ${score}/100` : ""}
    </span>
  );
}

export function EmptyState({ message }: { message: string }) {
  return (
    <div className="sn-card" style={{ color: "var(--muted)", textAlign: "center", padding: "2rem" }}>
      {message}
    </div>
  );
}
