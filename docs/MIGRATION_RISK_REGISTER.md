# PhishLens — Migration Risk Register

| Risk | Severity | Mitigation |
| :--- | :---: | :--- |
| **Cloudflare Containers Paid Plan** | Medium | Requires Workers Paid ($5/mo); budget and configure scale-to-zero. |
| **Container Cold Starts (1–3s)** | Medium | Keep Docker image slim (`python:3.12-slim`), preload `joblib` on startup. |
| **D1 Lacks PostgreSQL RLS** | High | Enforce `WHERE user_id = session.user.id` in every Worker repository call + BOLA tests. |
| **Numerical Drift** | High | Pin `scikit-learn==1.10.0`, `numpy`, `scipy`, `joblib` in container and run parity tests. |
| **Email Delivery for Auth** | Low | Integrate Resend/Postmark in Better Auth for verification & password reset. |
