import { useState, type FormEvent } from "react";
import { authClient } from "../lib/authClient";

export function AccountPage({ onSignedOut }: { onSignedOut: () => void }) {
  const { data: session } = authClient.useSession();
  const user = session?.user;
  const [currentPassword, setCurrentPassword] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [pwMsg, setPwMsg] = useState<string | null>(null);
  const [pwErr, setPwErr] = useState<string | null>(null);
  const [deleteConfirm, setDeleteConfirm] = useState("");

  const handlePasswordChange = async (e: FormEvent) => {
    e.preventDefault();
    setPwMsg(null);
    setPwErr(null);
    if (newPassword.length < 8) {
      setPwErr("New password must be at least 8 characters.");
      return;
    }
    try {
      const res = await authClient.changePassword({
        currentPassword,
        newPassword,
        revokeOtherSessions: true,
      });
      if (res.error) {
        setPwErr(res.error.message || "Unable to update password.");
      } else {
        setPwMsg("Password updated.");
        setCurrentPassword("");
        setNewPassword("");
      }
    } catch {
      setPwErr("Unable to update password.");
    }
  };

  const handleLogout = async () => {
    try {
      await authClient.signOut();
    } finally {
      onSignedOut();
    }
  };

  const handleDeleteAccount = async () => {
    if (deleteConfirm !== "DELETE") return;
    try {
      await authClient.deleteUser();
      onSignedOut();
    } catch {
      setPwErr("Unable to delete account.");
    }
  };

  return (
    <div>
      <div className="pl-page-header">
        <div>
          <h1 className="pl-page-title">Account Settings</h1>
          <p className="pl-page-sub">Manage your profile, password, active session, and account lifecycle.</p>
        </div>
      </div>

      <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
        <div className="pl-card">
          <h2 className="pl-card-title">Profile Information</h2>
          <div className="pl-grid-2">
            <div className="pl-well">
              <div className="pl-label">Name</div>
              <div style={{ fontWeight: 600 }}>{user?.name || "Demo User"}</div>
            </div>
            <div className="pl-well">
              <div className="pl-label">Email</div>
              <div style={{ fontWeight: 600 }}>{user?.email || "Not signed in (Demo Mode)"}</div>
            </div>
          </div>
        </div>

        <div className="pl-card">
          <h2 className="pl-card-title">Password management</h2>
          {pwMsg && <div className="pl-alert pl-alert-safe" style={{ marginBottom: 12 }}>{pwMsg}</div>}
          {pwErr && <div className="pl-alert pl-alert-danger" style={{ marginBottom: 12 }}>{pwErr}</div>}
          <form onSubmit={handlePasswordChange} className="pl-grid-2" style={{ alignItems: "end" }}>
            <div>
              <label className="pl-label" htmlFor="cur-pw">Current password</label>
              <input
                id="cur-pw"
                type="password"
                className="pl-input"
                value={currentPassword}
                onChange={(e) => setCurrentPassword(e.target.value)}
                required
              />
            </div>
            <div>
              <label className="pl-label" htmlFor="new-pw">New password</label>
              <input
                id="new-pw"
                type="password"
                className="pl-input"
                value={newPassword}
                onChange={(e) => setNewPassword(e.target.value)}
                required
              />
            </div>
            <div>
              <button type="submit" className="pl-btn pl-btn-primary" disabled={!user}>
                Update password
              </button>
            </div>
          </form>
        </div>

        <div className="pl-card" style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 16 }}>
          <div>
            <h2 className="pl-card-title" style={{ marginBottom: 4 }}>Active session</h2>
            <div style={{ color: "var(--muted)", fontSize: 12 }}>
              {user ? "Signed in with Better Auth session cookie." : "Currently browsing in anonymous Demo Mode."}
            </div>
          </div>
          <button type="button" className="pl-btn" onClick={handleLogout}>
            Log out
          </button>
        </div>

        <div className="pl-card" style={{ borderColor: "rgba(239, 68, 68, 0.35)", background: "rgba(239, 68, 68, 0.04)" }}>
          <h2 className="pl-card-title" style={{ color: "var(--danger)" }}>Delete account</h2>
          <p style={{ margin: "0 0 12px", color: "var(--muted)", fontSize: 12 }}>
            Permanently remove your account and all saved analysis history. Type <strong>DELETE</strong> to confirm.
          </p>
          <div style={{ display: "flex", gap: 10, maxWidth: 360 }}>
            <input
              type="text"
              className="pl-input"
              placeholder="Type DELETE"
              value={deleteConfirm}
              onChange={(e) => setDeleteConfirm(e.target.value)}
            />
            <button
              type="button"
              className="pl-btn pl-btn-danger"
              disabled={!user || deleteConfirm !== "DELETE"}
              onClick={handleDeleteAccount}
            >
              Delete account
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
