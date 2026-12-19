import { useCallback, useState, type ReactNode } from "react";
import { BrowserRouter, Navigate, Route, Routes, useNavigate } from "react-router-dom";
import { Sidebar } from "./components/Sidebar";
import { TopBar } from "./components/TopBar";
import { authClient } from "./lib/authClient";
import { ThemeProvider } from "./lib/theme";
import { AboutPage } from "./pages/AboutPage";
import { AccountPage } from "./pages/AccountPage";
import { AnalysePage } from "./pages/AnalysePage";
import { DashboardPage } from "./pages/DashboardPage";
import { EmailVerificationPage } from "./pages/EmailVerificationPage";
import { ForgotPasswordPage } from "./pages/ForgotPasswordPage";
import { HistoryPage } from "./pages/HistoryPage";
import { LoginPage } from "./pages/LoginPage";
import { ReportsPage } from "./pages/ReportsPage";
import { SettingsPage } from "./pages/SettingsPage";
import { SignupPage } from "./pages/SignupPage";
import { ThreatAnalyticsPage } from "./pages/ThreatAnalyticsPage";
import "./styles/theme.css";

function RequireAuth({ children }: { children: ReactNode }) {
  const { data: session, isPending } = authClient.useSession();
  if (isPending) {
    return <div className="pl-card" style={{ color: "var(--muted)" }}>Checking session...</div>;
  }
  if (!session?.user) {
    return <Navigate to="/login" replace />;
  }
  return <>{children}</>;
}

function AppShell({ children }: { children: ReactNode }) {
  const [mobileOpen, setMobileOpen] = useState(false);
  const closeMobile = useCallback(() => setMobileOpen(false), []);
  return (
    <div className="pl-shell">
      <Sidebar mobileOpen={mobileOpen} onCloseMobile={closeMobile} />
      <div className="pl-main-wrap">
        <TopBar mobileOpen={mobileOpen} onOpenMobile={() => setMobileOpen(true)} />
        <main className="pl-main">{children}</main>
      </div>
    </div>
  );
}

function NotFoundPage() {
  const navigate = useNavigate();
  return (
    <div className="pl-card" style={{ maxWidth: 460, margin: "40px auto", textAlign: "center" }}>
      <h1 className="pl-page-title" style={{ marginBottom: 8 }}>404 — Page not found</h1>
      <p className="pl-page-sub" style={{ marginBottom: 20 }}>
        The requested route does not exist.
      </p>
      <button type="button" className="pl-btn pl-btn-primary" onClick={() => navigate("/analyse")}>
        Go to Analyse
      </button>
    </div>
  );
}

function AppRoutes() {
  const navigate = useNavigate();
  const [verifyEmail, setVerifyEmail] = useState("");

  return (
    <Routes>
      <Route path="/" element={<Navigate to="/analyse" replace />} />
      <Route
        path="/login"
        element={
          <LoginPage
            onSuccess={() => navigate("/dashboard")}
            onGoSignup={() => navigate("/signup")}
            onGoForgot={() => navigate("/forgot-password")}
            onDemo={() => navigate("/analyse")}
          />
        }
      />
      <Route
        path="/signup"
        element={
          <SignupPage
            onSuccess={() => navigate("/dashboard")}
            onGoLogin={() => navigate("/login")}
            onVerifyNeeded={(email) => {
              setVerifyEmail(email);
              navigate("/verify-email");
            }}
          />
        }
      />
      <Route path="/forgot-password" element={<ForgotPasswordPage onBackToLogin={() => navigate("/login")} />} />
      <Route path="/verify-email" element={<EmailVerificationPage email={verifyEmail} onBackToLogin={() => navigate("/login")} />} />

      <Route
        path="/dashboard"
        element={
          <AppShell>
            <DashboardPage onNavigate={(path) => navigate(path)} />
          </AppShell>
        }
      />
      <Route
        path="/analyse"
        element={
          <AppShell>
            <AnalysePage />
          </AppShell>
        }
      />
      <Route
        path="/history"
        element={
          <AppShell>
            <RequireAuth>
              <HistoryPage />
            </RequireAuth>
          </AppShell>
        }
      />
      <Route
        path="/reports"
        element={
          <AppShell>
            <RequireAuth>
              <ReportsPage />
            </RequireAuth>
          </AppShell>
        }
      />
      <Route
        path="/analytics"
        element={
          <AppShell>
            <RequireAuth>
              <ThreatAnalyticsPage />
            </RequireAuth>
          </AppShell>
        }
      />
      <Route
        path="/settings"
        element={
          <AppShell>
            <SettingsPage />
          </AppShell>
        }
      />
      <Route
        path="/help"
        element={
          <AppShell>
            <AboutPage />
          </AppShell>
        }
      />
      <Route
        path="/account"
        element={
          <AppShell>
            <RequireAuth>
              <AccountPage onSignedOut={() => navigate("/login")} />
            </RequireAuth>
          </AppShell>
        }
      />
      <Route
        path="*"
        element={
          <AppShell>
            <NotFoundPage />
          </AppShell>
        }
      />
    </Routes>
  );
}

export default function App() {
  return (
    <ThemeProvider>
      <BrowserRouter>
        <AppRoutes />
      </BrowserRouter>
    </ThemeProvider>
  );
}
