import { useState } from "react";
import { Sidebar, type PageId } from "./components/Sidebar";
import { ThemeProvider } from "./lib/theme";
import { AboutPage } from "./pages/AboutPage";
import { AccountPage } from "./pages/AccountPage";
import { AnalysePage } from "./pages/AnalysePage";
import { DashboardPage } from "./pages/DashboardPage";
import { EmailAnalyzerPage } from "./pages/EmailAnalyzerPage";
import { HistoryPage } from "./pages/HistoryPage";
import { LoginPage } from "./pages/LoginPage";
import { ModelInsightsPage } from "./pages/ModelInsightsPage";
import { QRScannerPage } from "./pages/QRScannerPage";
import { SettingsPage } from "./pages/SettingsPage";
import { SignupPage } from "./pages/SignupPage";
import { ThreatAnalyticsPage } from "./pages/ThreatAnalyticsPage";
import "./styles/theme.css";

export default function App() {
  const [page, setPage] = useState<PageId>("analyse");

  return (
    <ThemeProvider>
      <div className="sn-shell">
        <Sidebar active={page} onNavigate={setPage} />
        <main className="sn-main">
          {page === "dashboard" && <DashboardPage onNavigate={setPage} />}
          {page === "analyse" && <AnalysePage />}
          {page === "email" && <EmailAnalyzerPage />}
          {page === "qr" && <QRScannerPage />}
          {page === "history" && <HistoryPage />}
          {page === "analytics" && <ThreatAnalyticsPage />}
          {page === "insights" && <ModelInsightsPage />}
          {page === "settings" && <SettingsPage />}
          {page === "about" && <AboutPage />}
          {page === "login" && <LoginPage onSuccess={() => setPage("analyse")} onGoSignup={() => setPage("signup")} />}
          {page === "signup" && <SignupPage onSuccess={() => setPage("analyse")} onGoLogin={() => setPage("login")} />}
          {page === "account" && <AccountPage onSignedOut={() => setPage("login")} />}
        </main>
      </div>
    </ThemeProvider>
  );
}
