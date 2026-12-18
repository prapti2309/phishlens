# PhishLens — D1 Database Schema

- **Better Auth Tables:** `user`, `session`, `account`, `verification`.
- **Application Tables:**
  - `analyses` (`id`, `user_id` FK -> `user.id` ON DELETE CASCADE, `input_type`, `input_preview`, `predicted_class`, `confidence`, `threat_score`, `model_version`, `analysis_result`, `created_at`, indexed on `(user_id, id DESC)`).
  - `feedback` (`id`, `user_id` FK -> `user.id` ON DELETE CASCADE, `analysis_id` FK -> `analyses.id` ON DELETE SET NULL, `feedback_type`, `comments`, `status`, `created_at`, indexed on `user_id`).
