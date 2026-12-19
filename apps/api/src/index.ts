import { Hono } from "hono";
import { cors } from "hono/cors";
import { createAuth } from "./auth";
import { createAnalysisRecord, createUserFeedback, deleteUserAccountData, deleteUserAnalysis, listUserAnalyses } from "./db/repository";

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
  c.header("X-Content-Type-Options", "nosniff");
  c.header("X-Frame-Options", "DENY");
  c.header("Referrer-Policy", "strict-origin-when-cross-origin");
  c.header("Strict-Transport-Security", "max-age=31536000; includeSubDomains");
  await next();
});

async function checkRateLimit(c: any, prefix: string, limit = 30): Promise<"ok" | "limited" | "unavailable"> {
  const envName = c.env.ENVIRONMENT || "development";
  if (!c.env.CACHE) {
    return envName === "test" || envName === "development" ? "ok" : "unavailable";
  }
  try {
    const ip = c.req.header("cf-connecting-ip") || "anonymous";
    const key = `rl:${prefix}:${ip}`;
    const current = Number((await c.env.CACHE.get(key)) || "0");
    if (current >= limit) return "limited";
    await c.env.CACHE.put(key, String(current + 1), { expirationTtl: 60 });
    return "ok";
  } catch {
    return "unavailable";
  }
}

app.use("/api/*", async (c, next) => {
  const envName = c.env.ENVIRONMENT || "development";
  const origin = c.env.ALLOWED_ORIGIN || (envName === "development" || envName === "test" ? "http://localhost:5173" : "");
  const handler = cors({
    origin: origin || [],
    credentials: true,
    allowMethods: ["GET", "POST", "DELETE", "OPTIONS"],
    allowHeaders: ["Content-Type", "Authorization"],
  });
  return handler(c, next);
});

app.on(["GET", "POST"], "/api/auth/*", async (c) => {
  if (c.req.method === "POST") {
    const rl = await checkRateLimit(c, "auth", 20);
    if (rl === "limited") return c.json({ error: "Too many authentication requests." }, 429);
    if (rl === "unavailable") return c.json({ error: "Rate limiter unavailable." }, 503);
  }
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

function mapAnalysisRow(r: any) {
  let parsed: Record<string, any> = {};
  if (typeof r.analysisResult === "string") {
    try {
      parsed = JSON.parse(r.analysisResult) || {};
    } catch {
      parsed = {};
    }
  }
  return {
    id: String(r.id),
    input_preview: r.inputPreview ?? "",
    method: r.inputType ?? "text",
    risk_score: Number(r.threatScore ?? parsed.combined_score ?? 0),
    prediction: r.predictedClass ?? parsed.label ?? "Unknown",
    probability: Number(r.confidence ?? parsed.probability ?? 0),
    model_version: r.modelVersion ?? parsed.model_version ?? "2.0.0",
    created_at: r.createdAt ?? "",
    risk_band: parsed.risk_band,
    threshold: parsed.threshold,
    suspicious_phrases: parsed.suspicious_phrases,
    extracted_urls: parsed.extracted_urls,
    signals: parsed.signals ?? parsed.top_features,
    recommended_action: parsed.recommended_action,
  };
}

app.get("/api/v1/history", async (c) => {
  const u = await requireSessionUser(c);
  if (!u || !c.env.DB) return c.json({ error: "Unauthorized" }, 401);
  const rows = await listUserAnalyses(c.env.DB, u.id);
  return c.json({ items: rows.map(mapAnalysisRow) });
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
  const phishing = rows.filter((r) => {
    const lbl = String(r.predictedClass || "").toLowerCase();
    return lbl.includes("phish") || lbl.includes("scam") || Number(r.threatScore ?? 0) >= 60;
  }).length;
  const legitimate = total - phishing;
  const highRisk = rows.filter((r) => Number(r.threatScore ?? 0) >= 60).length;
  const caution = rows.filter((r) => Number(r.threatScore ?? 0) > 29 && Number(r.threatScore ?? 0) < 60).length;
  const lowRisk = rows.filter((r) => Number(r.threatScore ?? 0) <= 29).length;
  const by_method: Record<string, number> = { text: 0, email: 0, qr: 0 };
  const dateCounts = new Map<string, number>();
  for (const r of rows) {
    const m = String(r.inputType || "text").toLowerCase();
    by_method[m] = (by_method[m] ?? 0) + 1;
    const day = String(r.createdAt || "").slice(0, 10);
    if (day) dateCounts.set(day, (dateCounts.get(day) ?? 0) + 1);
  }
  const timeline = Array.from(dateCounts.entries())
    .sort(([a], [b]) => a.localeCompare(b))
    .map(([date, count]) => ({ date, count }));
  return c.json({
    total,
    phishing,
    legitimate,
    high_risk_count: highRisk,
    by_method,
    timeline,
    lowRisk,
    caution,
    highRisk,
  });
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
  const safeName = key.replace(/[^a-zA-Z0-9._-]/g, "_");
  return new Response(obj.body, {
    headers: { "Content-Type": "application/pdf", "Content-Disposition": `attachment; filename="${safeName}"` },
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
  const rl = await checkRateLimit(c, "analyze", 30);
  if (rl === "limited") return c.json({ error: "Rate limit exceeded." }, 429);
  if (rl === "unavailable") return c.json({ error: "Rate limiter unavailable." }, 503);
  const cl = Number(c.req.header("content-length") || "0");
  if (cl > 5 * 1024 * 1024) return c.json({ error: "Request body exceeds 5 MB limit." }, 413);
  const baseUrl = c.env.INFERENCE_URL;
  if (!baseUrl) return c.json({ error: "Inference service not configured." }, 503);
  const form = await c.req.formData().catch(() => null);
  const file = form?.get("file") as File | null;
  if (!file) return c.json({ error: "Missing .eml file." }, 400);
  if (file.size === 0) return c.json({ error: "Empty file." }, 400);
  if (file.size > 5 * 1024 * 1024) return c.json({ error: "File exceeds 5 MB limit." }, 413);
  if (!file.name.toLowerCase().endsWith(".eml")) return c.json({ error: "Only .eml files are allowed." }, 400);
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
  const rl = await checkRateLimit(c, "analyze", 30);
  if (rl === "limited") return c.json({ error: "Rate limit exceeded." }, 429);
  if (rl === "unavailable") return c.json({ error: "Rate limiter unavailable." }, 503);
  const cl = Number(c.req.header("content-length") || "0");
  if (cl > 5 * 1024 * 1024) return c.json({ error: "Request body exceeds 5 MB limit." }, 413);
  const baseUrl = c.env.INFERENCE_URL;
  if (!baseUrl) return c.json({ error: "Inference service not configured." }, 503);
  const form = await c.req.formData().catch(() => null);
  const file = form?.get("file") as File | null;
  if (!file) return c.json({ error: "Missing QR image." }, 400);
  if (file.size === 0) return c.json({ error: "Empty image." }, 400);
  if (file.size > 5 * 1024 * 1024) return c.json({ error: "Image exceeds 5 MB limit." }, 413);
  if (!/\.(png|jpg|jpeg|webp)$/i.test(file.name)) return c.json({ error: "Unsupported image extension." }, 400);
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
  const rl = await checkRateLimit(c, "analyze", 30);
  if (rl === "limited") return c.json({ error: "Rate limit exceeded. Please wait a minute." }, 429);
  if (rl === "unavailable") return c.json({ error: "Rate limiter unavailable." }, 503);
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
      signal: AbortSignal.timeout(15000),
    });
    const data = (await resp.json()) as any;
    if (resp.ok && c.env.DB) {
      const u = await requireSessionUser(c).catch(() => null);
      if (u) {
        try {
          await createAnalysisRecord(c.env.DB, u.id, {
            inputType: "text",
            inputPreview: text.slice(0, 140),
            predictedClass: String(data.label || "Unknown"),
            confidence: Number(data.probability || 0),
            threatScore: Number(data.combined_score || 0),
            modelVersion: String(data.model_version || "2.0.0"),
            analysisResult: JSON.stringify(data),
            createdAt: new Date().toISOString(),
          });
        } catch (err) {
          console.error("D1 persistence failed:", err instanceof Error ? err.name : "unknown_error");
          return c.json({ error: "Failed to persist analysis record." }, 500);
        }
      }
    }
    return c.json(data, resp.status as 200);
  } catch (err) {
    console.error("Inference request failed:", err instanceof Error ? err.name : "unknown_error");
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
