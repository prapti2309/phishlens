import { useTheme, type ThemeMode } from "../lib/theme";

export function SettingsPage() {
  const { mode, setMode } = useTheme();
  const modes: ThemeMode[] = ["Dark", "Light", "System"];

  return (
    <div>
      <h2 style={{ margin: "0 0 1rem 0" }}>Settings</h2>
      <div className="sn-card">
        <div style={{ fontWeight: 600, marginBottom: "0.6rem" }}>Appearance</div>
        <div style={{ display: "flex", gap: "0.5rem" }}>
          {modes.map((m) => (
            <button
              key={m}
              className={mode === m ? "sn-btn-primary" : "sn-btn-secondary"}
              onClick={() => setMode(m)}
            >
              {m}
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}
