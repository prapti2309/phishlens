import { authClient } from "../lib/authClient";

export function AccountPage({ onSignedOut }: { onSignedOut: () => void }) {
  const { data: session } = authClient.useSession();

  const handleSignOut = async () => {
    await authClient.signOut();
    onSignedOut();
  };

  if (!session?.user) {
    return <div className="sn-card">Please sign in to view your account.</div>;
  }

  return (
    <div>
      <h2 style={{ margin: "0 0 1rem 0" }}>Account</h2>
      <div className="sn-card">
        <div><strong>Email:</strong> {session.user.email}</div>
        <div style={{ color: "var(--muted)", marginTop: "0.25rem" }}>Name: {session.user.name}</div>
      </div>
      <button className="sn-btn-secondary" onClick={handleSignOut}>Sign out</button>
    </div>
  );
}
