# PhishLens — User Isolation Security Report

- **Server-Derived Identity:** `requireSessionUser(c)` in `apps/api/src/index.ts` resolves `session.user.id` from Better Auth; client-supplied `user_id` is never accepted.
- **Repository Scoping:** Every query in `apps/api/src/db/repository.ts` filters by `eq(analyses.userId, authenticatedUserId)` / `eq(feedback.userId, authenticatedUserId)`.
- **Unauthenticated Access:** Verified by `apps/api/src/index.test.ts` (`401` on all protected routes).
