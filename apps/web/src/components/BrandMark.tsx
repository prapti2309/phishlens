export function BrandMark() {
  return (
    <div style={{ display: "flex", alignItems: "center", gap: "0.55rem", fontWeight: 700, fontSize: "1.05rem" }}>
      <span
        style={{
          width: 28,
          height: 28,
          borderRadius: 8,
          background: "var(--accent)",
          color: "#FFFFFF",
          display: "inline-flex",
          alignItems: "center",
          justifyContent: "center",
          fontSize: "0.85rem",
        }}
      >
        P
      </span>
      <span>PhishLens</span>
    </div>
  );
}
