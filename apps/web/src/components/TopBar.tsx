import { useLocation, useNavigate } from "react-router-dom";
import { useTheme } from "../lib/theme";

const SECTION_LABELS: Record<string, string> = {
  "/dashboard": "Overview",
  "/analyse": "Analyse",
  "/history": "Analysis History",
  "/reports": "Reports",
  "/analytics": "Analytics",
  "/settings": "Settings",
  "/help": "Help & Support",
  "/account": "Account Settings",
};

export function TopBar() {
  const location = useLocation();
  const navigate = useNavigate();
  const { mode, setMode } = useTheme();
  const nextMode = mode === "Dark" ? "Light" : "Dark";
  const label = SECTION_LABELS[location.pathname] || "Workspace";

  return (
    <header className="pl-topbar">
      <div className="pl-breadcrumb">
        <span>PhishLens</span>
        <span>/</span>
        <strong>{label}</strong>
      </div>
      <div className="pl-topbar-right">
        <button
          type="button"
          className="pl-btn pl-btn-sm"
          onClick={() => setMode(nextMode)}
          title={`Switch to ${nextMode} theme`}
        >
          {mode}
        </button>
        <button type="button" className="pl-btn pl-btn-sm" onClick={() => navigate("/account")}>
          Account
        </button>
      </div>
    </header>
  );
}
