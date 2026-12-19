import { useEffect } from "react";
import { useLocation, useNavigate } from "react-router-dom";
import { authClient } from "../lib/authClient";

const NAV_ITEMS: { path: string; label: string }[] = [
  { path: "/dashboard", label: "Overview" },
  { path: "/analyse", label: "Analyse" },
  { path: "/history", label: "Analysis History" },
  { path: "/reports", label: "Reports" },
  { path: "/analytics", label: "Analytics" },
  { path: "/settings", label: "Settings" },
  { path: "/help", label: "Help & Support" },
];

interface SidebarProps {
  mobileOpen?: boolean;
  onCloseMobile?: () => void;
}

export function Sidebar({ mobileOpen = false, onCloseMobile }: SidebarProps) {
  const location = useLocation();
  const navigate = useNavigate();
  const { data: session } = authClient.useSession();
  const user = session?.user;
  const displayName = user?.name || user?.email?.split("@")[0] || "Demo User";
  const displayEmail = user?.email || "demo@phishlens.local";
  const initials = displayName
    .split(" ")
    .map((p) => p[0])
    .join("")
    .slice(0, 2)
    .toUpperCase();

  useEffect(() => {
    onCloseMobile?.();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [location.pathname]);

  useEffect(() => {
    if (!mobileOpen) return;
    const prevOverflow = document.body.style.overflow;
    document.body.style.overflow = "hidden";
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") onCloseMobile?.();
    };
    window.addEventListener("keydown", onKeyDown);
    return () => {
      document.body.style.overflow = prevOverflow;
      window.removeEventListener("keydown", onKeyDown);
    };
  }, [mobileOpen, onCloseMobile]);

  const handleNav = (path: string) => {
    navigate(path);
    onCloseMobile?.();
  };

  const handleLogout = async () => {
    try {
      await authClient.signOut();
    } catch {
      // ignore
    }
    onCloseMobile?.();
    navigate("/login");
  };

  return (
    <>
      {mobileOpen && (
        <div
          className="pl-sidebar-backdrop"
          onClick={onCloseMobile}
          aria-hidden="true"
        />
      )}
      <aside
        id="pl-mobile-sidebar"
        className={`pl-sidebar ${mobileOpen ? "open" : ""}`}
        aria-label="Sidebar navigation"
      >
        <div>
          <div className="pl-brand" style={{ justifyContent: "space-between" }}>
            <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
              <div className="pl-brand-badge" aria-hidden="true">
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2">
                  <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z" />
                </svg>
              </div>
              <span className="pl-brand-name">PhishLens</span>
            </div>
            <button
              type="button"
              className="pl-mobile-close"
              onClick={onCloseMobile}
              aria-label="Close navigation menu"
            >
              ×
            </button>
          </div>

          <nav className="pl-nav" aria-label="Main navigation">
            {NAV_ITEMS.map((item) => (
              <button
                key={item.path}
                type="button"
                className={`pl-nav-item ${location.pathname === item.path ? "active" : ""}`}
                onClick={() => handleNav(item.path)}
              >
                <span>{item.label}</span>
              </button>
            ))}
          </nav>
        </div>

        <div className="pl-sidebar-footer">
          <div className="pl-user-chip">
            <div className="pl-avatar">{initials}</div>
            <div className="pl-user-meta">
              <div className="pl-user-name">{displayName}</div>
              <div className="pl-user-email">{displayEmail}</div>
            </div>
          </div>
          <div className="pl-sidebar-actions">
            <button type="button" className="pl-btn pl-btn-sm" style={{ flex: 1 }} onClick={() => handleNav("/account")}>
              Account
            </button>
            {user ? (
              <button type="button" className="pl-btn pl-btn-sm" style={{ flex: 1 }} onClick={handleLogout}>
                Logout
              </button>
            ) : (
              <button type="button" className="pl-btn pl-btn-primary pl-btn-sm" style={{ flex: 1 }} onClick={() => handleNav("/login")}>
                Sign in
              </button>
            )}
          </div>
        </div>
      </aside>
    </>
  );
}
