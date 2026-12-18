import { Hono } from "hono";
import { cors } from "hono/cors";
import { createAuth } from "./auth";
import { createUserFeedback, deleteUserAccountData, deleteUserAnalysis, listUserAnalyses } from "./db/repository";

export interface Env {
  ENVIRONMENT: string;
  INFERENCE_URL?: string;
  ALLOWED_ORIGIN?: string;
  BETTER_AUTH_SECRET?: string;
  BETTER_AUTH_URL?: string;
  DB?: D1Database;
  REPORTS_BUCKET?: R2Bucket;
  CACHE?: KVNamespace;
  ANALYSIS_QUEUE?: Queue;
}

const app = new Hono<{ Bindings: Env }>();

app.use("*", async (c, next) => {
  const reqId = crypto.randomUUID();
  c.header("X-Request-Id", reqId);
  await next();
});

app.use("/api/*", async (c, next) => {
  const origin = c.env.ALLOWED_ORIGIN || "http://localhost:5173";
  const handler = cors({
    origin,
    credentials: true,
    allowMethods: ["GET", "POST", "DELETE", "OPTIONS"],
    allowHeaders: ["Content-Type", "Authorization"],
  });
  return handler(c, next);
});

app.on(["GET", "POST"], "/api/auth/*", (c) => {
  if (!c.env.DB) {
    return c.json({ error: "Database not configured." }, 503);
  }
  const auth = createAuth(c.env);
  return auth.handler(c.req.raw);
});

async function requireSessionUser(c: any): Promise<{ id: string; email: string; name: string } | null> {
  if (!c.env.DB) return null;
  const auth = createAuth(c.env);
  const session = await auth.api.getSession({ headers: c.req.raw.headers });
  return session?.user ? { id: session.user.id, email: session.user.email, name: session.user.name } : null;
}

app.get("/api/v1/auth/me", async (c) => {
  const u = await requireSessionUser(c);
  if (!u) return c.json({ error: "Unauthorized" }, 401);
  return c.json({ user: u });
});

app.get("/api/v1/account", async (c) => {
  const u = await requireSessionUser(c);
  if (!u) return c.json({ error: "Unauthorized" }, 401);
  return c.json({ account: u });
});

app.delete("/api/v1/account", async (c) => {
  const u = await requireSessionUser(c);
  if (!u || !c.env.DB) return c.json({ error: "Unauthorized" }, 401);
  await deleteUserAccountData(c.env.DB, u.id);
  return c.json({ deleted: true });
});

app.get("/api/v1/history", async (c) => {
  const u = await requireSessionUser(c);
  if (!u || !c.env.DB) return c.json({ error: "Unauthorized" }, 401);
  const rows = await listUserAnalyses(c.env.DB, u.id);
  return c.json({ items: rows });
});

app.delete("/api/v1/history/:id", async (c) => {
  const u = await requireSessionUser(c);
  if (!u || !c.env.DB) return c.json({ error: "Unauthorized" }, 401);
  const id = Number(c.req.param("id"));
  if (!Number.isInteger(id) || id <= 0) return c.json({ error: "Invalid ID" }, 400);
  const deleted = await deleteUserAnalysis(c.env.DB, u.id, id);
  return deleted ? c.json({ deleted: true }) : c.json({ error: "Not found" }, 404);
});

app.get("/api/v1/analytics", async (c) => {
  const u = await requireSessionUser(c);
  if (!u || !c.env.DB) return c.json({ error: "Unauthorized" }, 401);
  const rows = await listUserAnalyses(c.env.DB, u.id, 500);
  const total = rows.length;
  const highRisk = rows.filter((r) => r.threatScore > 59).length;
  const caution = rows.filter((r) => r.threatScore > 29 && r.threatScore <= 59).length;
  const lowRisk = rows.filter((r) => r.threatScore <= 29).length;
  return c.json({ total, lowRisk, caution, highRisk });
});

app.post("/api/v1/feedback", async (c) => {
  const u = await requireSessionUser(c);
  if (!u || !c.env.DB) return c.json({ error: "Unauthorized" }, 401);
  const body = (await c.req.json().catch(() => ({}))) as {
    analysisId?: number;
    feedbackType?: string;
    comments?: string;
  };
  if (!body.analysisId || !body.feedbackType) {
    return c.json({ error: "analysisId and feedbackType are required." }, 400);
  }
  const fb = await createUserFeedback(c.env.DB, u.id, body.analysisId, body.feedbackType, body.comments);
  return fb ? c.json({ feedback: fb }, 201) : c.json({ error: "Analysis not found" }, 404);
});

app.get("/api/v1/reports/:key", async (c) => {
  const u = await requireSessionUser(c);
  if (!u || !c.env.REPORTS_BUCKET) return c.json({ error: "Unauthorized" }, 401);
  const key = c.req.param("key");
  // Enforce user-prefix ownership on private R2 objects
  if (!key.startsWith(`${u.id}_`)) {
    return c.json({ error: "Forbidden" }, 403);
  }
  const obj = await c.env.REPORTS_BUCKET.get(key);
  if (!obj) return c.json({ error: "Not found" }, 404);
  return new Response(obj.body, {
    headers: { "Content-Type": "application/pdf", "Content-Disposition": `attachment; filename="${key}"` },
  });
});

app.post("/api/v1/reports/generate", async (c) => {
  const u = await requireSessionUser(c);
  if (!u || !c.env.REPORTS_BUCKET) return c.json({ error: "Unauthorized" }, 401);
  const baseUrl = c.env.INFERENCE_URL;
  if (!baseUrl) return c.json({ error: "Inference service not configured." }, 503);
  const body = (await c.req.json().catch(() => ({}))) as { text?: string };
  const text = typeof body.text === "string" ? body.text.trim() : "";
  if (text.length < 3 || text.length > 10000) return c.json({ error: "Invalid text." }, 400);
  try {
    const resp = await fetch(`${baseUrl.replace(/\/$/, "")}/internal/v1/report`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text }),
      signal: AbortSignal.timeout(10000),
    });
    if (!resp.ok) return c.json({ error: "Report generation failed." }, 502);
    const pdfBytes = await resp.arrayBuffer();
    const key = `${u.id}_${crypto.randomUUID()}.pdf`;
    await c.env.REPORTS_BUCKET.put(key, pdfBytes, {
      httpMetadata: { contentType: "application/pdf" },
    });
    return c.json({ key }, 201);
  } catch {
    return c.json({ error: "Inference service unavailable." }, 503);
  }
});

app.delete("/api/v1/reports/:key", async (c) => {
  const u = await requireSessionUser(c);
  if (!u || !c.env.REPORTS_BUCKET) return c.json({ error: "Unauthorized" }, 401);
  const key = c.req.param("key");
  if (!key.startsWith(`${u.id}_`)) return c.json({ error: "Forbidden" }, 403);
  await c.env.REPORTS_BUCKET.delete(key);
  return c.json({ deleted: true });
});

app.post("/api/v1/analyze/email", async (c) => {
  const baseUrl = c.env.INFERENCE_URL;
  if (!baseUrl) return c.json({ error: "Inference service not configured." }, 503);
  const form = await c.req.formData().catch(() => null);
  if (!form || !form.get("file")) return c.json({ error: "Missing .eml file." }, 400);
  try {
    const resp = await fetch(`${baseUrl.replace(/\/$/, "")}/internal/v1/email`, {
      method: "POST",
      body: form,
      signal: AbortSignal.timeout(10000),
    });
    return c.json(await resp.json(), resp.status as 200);
  } catch {
    return c.json({ error: "Inference service unavailable." }, 503);
  }
});

app.post("/api/v1/analyze/qr", async (c) => {
  const baseUrl = c.env.INFERENCE_URL;
  if (!baseUrl) return c.json({ error: "Inference service not configured." }, 503);
  const form = await c.req.formData().catch(() => null);
  if (!form || !form.get("file")) return c.json({ error: "Missing QR image." }, 400);
  try {
    const resp = await fetch(`${baseUrl.replace(/\/$/, "")}/internal/v1/qr`, {
      method: "POST",
      body: form,
      signal: AbortSignal.timeout(10000),
    });
    return c.json(await resp.json(), resp.status as 200);
  } catch {
    return c.json({ error: "Inference service unavailable." }, 503);
  }
});

app.get("/api/health", (c) => {
  return c.json({
    status: "healthy",
    service: "phishlens-api",
    version: "0.1.0",
    environment: c.env.ENVIRONMENT || "development",
  });
});

app.get("/api/health/inference", async (c) => {
  const baseUrl = c.env.INFERENCE_URL;
  if (!baseUrl) {
    return c.json({ status: "not_configured", service: "inference" }, 503);
  }
  try {
    const resp = await fetch(`${baseUrl.replace(/\/$/, "")}/health`, {
      signal: AbortSignal.timeout(3000),
    });
    if (!resp.ok) {
      return c.json({ status: "unavailable", service: "inference", code: resp.status }, 503);
    }
    const data = await resp.json();
    return c.json({ status: "healthy", service: "inference", details: data });
  } catch {
    return c.json({ status: "unavailable", service: "inference" }, 503);
  }
});

app.get("/api/health/storage", (c) => {
  const hasR2 = Boolean(c.env.REPORTS_BUCKET);
  const hasKV = Boolean(c.env.CACHE);
  const hasQueue = Boolean(c.env.ANALYSIS_QUEUE);
  const healthy = hasR2 && hasKV && hasQueue;
  return c.json(
    {
      status: healthy ? "healthy" : "degraded",
      bindings: { r2: hasR2, kv: hasKV, queue: hasQueue },
    },
    healthy ? 200 : 503
  );
});

app.get("/api/health/database", async (c) => {
  if (!c.env.DB) {
    return c.json({ status: "not_configured", service: "d1" }, 503);
  }
  try {
    const row = await c.env.DB.prepare("SELECT 1 AS ok").first<{ ok: number }>();
    return c.json({ status: row?.ok === 1 ? "healthy" : "unavailable", service: "d1" });
  } catch {
    return c.json({ status: "unavailable", service: "d1" }, 503);
  }
});

async function handleAnalyzeText(c: any) {
  const body = (await c.req.json().catch(() => ({}))) as { text?: string };
  const text = typeof body.text === "string" ? body.text.trim() : "";
  if (text.length < 3 || text.length > 10000) {
    return c.json({ error: "Message must be between 3 and 10,000 characters." }, 400);
  }
  const baseUrl = c.env.INFERENCE_URL;
  if (!baseUrl) {
    return c.json({ error: "Inference service is not configured." }, 503);
  }
  try {
    const resp = await fetch(`${baseUrl.replace(/\/$/, "")}/internal/v1/predict`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text }),
      signal: AbortSignal.timeout(10000),
    });
    const data = await resp.json();
    return c.json(data, resp.status as 200);
  } catch {
    return c.json({ error: "Inference service unavailable." }, 503);
  }
}

async function handleModelInsights(c: any) {
  const baseUrl = c.env.INFERENCE_URL;
  if (!baseUrl) {
    return c.json({ error: "Inference service is not configured." }, 503);
  }
  try {
    const resp = await fetch(`${baseUrl.replace(/\/$/, "")}/internal/v1/model-info`, {
      signal: AbortSignal.timeout(3000),
    });
    const data = await resp.json();
    return c.json(data, resp.status as 200);
  } catch {
    return c.json({ error: "Inference service unavailable." }, 503);
  }
}

app.post("/api/v1/analyze/text", handleAnalyzeText);
app.post("/api/analyse", handleAnalyzeText);
app.get("/api/v1/model/insights", handleModelInsights);
app.get("/api/model-insights", handleModelInsights);

app.notFound((c) => c.json({ error: "Not found" }, 404));
app.onError((err, c) => {
  return c.json({ error: "Internal server error" }, 500);
});

export default {
  fetch: app.fetch,
  async queue(batch: MessageBatch, _env: Env): Promise<void> {
    for (const msg of batch.messages) {
      try {
        // Idempotent background task processing
        msg.ack();
      } catch {
        msg.retry();
      }
    }
  },
};
