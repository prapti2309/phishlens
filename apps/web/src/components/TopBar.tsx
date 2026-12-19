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

interface TopBarProps {
  mobileOpen?: boolean;
  onOpenMobile?: () => void;
}

export function TopBar({ mobileOpen = false, onOpenMobile }: TopBarProps) {
  const location = useLocation();
  const navigate = useNavigate();
  const { mode, setMode } = useTheme();
  const nextMode = mode === "Dark" ? "Light" : "Dark";
  const label = SECTION_LABELS[location.pathname] || "Workspace";

  return (
    <header className="pl-topbar">
      <div className="pl-topbar-left">
        <button
          type="button"
          className="pl-mobile-hamburger"
          onClick={onOpenMobile}
          aria-label="Open navigation menu"
          aria-expanded={mobileOpen}
          aria-controls="pl-mobile-sidebar"
        >
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
            <line x1="3" y1="6" x2="21" y2="6" />
            <line x1="3" y1="12" x2="21" y2="12" />
            <line x1="3" y1="18" x2="21" y2="18" />
          </svg>
        </button>

        <div className="pl-mobile-brand">
          <div className="pl-brand-badge" style={{ width: 26, height: 26 }} aria-hidden="true">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2">
              <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z" />
            </svg>
          </div>
          <span className="pl-brand-name" style={{ fontSize: 14 }}>PhishLens</span>
        </div>

        <div className="pl-breadcrumb">
          <span>PhishLens</span>
          <span>/</span>
          <strong>{label}</strong>
        </div>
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
        <button type="button" className="pl-btn pl-btn-sm pl-desktop-only" onClick={() => navigate("/account")}>
          Account
        </button>
      </div>
    </header>
  );
}
