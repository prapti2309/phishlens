import { describe, expect, it } from "vitest";
import app from "./index";

describe("PhishLens Workers API", () => {
  it("returns healthy status on GET /api/health", async () => {
    const res = await app.fetch(new Request("http://localhost/api/health"), { ENVIRONMENT: "test" } as any);
    expect(res.status).toBe(200);
    expect(res.headers.get("X-Content-Type-Options")).toBe("nosniff");
    expect(res.headers.get("X-Frame-Options")).toBe("DENY");
    const body = (await res.json()) as { status: string };
    expect(body.status).toBe("healthy");
  });

  it("validates empty, short, and oversized inputs on POST /api/v1/analyze/text", async () => {
    for (const text of ["", "hi", "a".repeat(10001)]) {
      const res = await app.fetch(
        new Request("http://localhost/api/v1/analyze/text", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ text }),
        }),
        { ENVIRONMENT: "test" } as any
      );
      expect(res.status).toBe(400);
    }
  });

  it("returns 503 when INFERENCE_URL is not configured", async () => {
    const res = await app.fetch(
      new Request("http://localhost/api/v1/analyze/text", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text: "Valid message" }),
      }),
      { ENVIRONMENT: "test" } as any
    );
    expect(res.status).toBe(503);
  });

  it("rejects unauthenticated access to protected auth/account/history routes", async () => {
    for (const [method, path] of [
      ["GET", "/api/v1/auth/me"],
      ["GET", "/api/v1/account"],
      ["DELETE", "/api/v1/account"],
      ["GET", "/api/v1/history"],
      ["DELETE", "/api/v1/history/1"],
      ["GET", "/api/v1/analytics"],
      ["POST", "/api/v1/feedback"],
      ["GET", "/api/v1/reports/user_a_report.pdf"],
      ["POST", "/api/v1/reports/generate"],
      ["DELETE", "/api/v1/reports/user_a_report.pdf"],
    ] as const) {
      const res = await app.fetch(new Request(`http://localhost${path}`, { method }), { ENVIRONMENT: "test" } as any);
      expect(res.status).toBe(401);
      expect(res.headers.get("X-Content-Type-Options")).toBe("nosniff");
      expect(res.headers.get("X-Frame-Options")).toBe("DENY");
    }
  });

  it("enforces KV rate limiting (429) on POST /api/v1/analyze/text", async () => {
    const store = new Map<string, string>();
    const mockKv = {
      get: async (k: string) => store.get(k) ?? null,
      put: async (k: string, v: string) => { store.set(k, v); },
    };
    store.set("rl:analyze:1.2.3.4", "30");
    const res = await app.fetch(
      new Request("http://localhost/api/v1/analyze/text", {
        method: "POST",
        headers: { "Content-Type": "application/json", "cf-connecting-ip": "1.2.3.4" },
        body: JSON.stringify({ text: "Hello world" }),
      }),
      { ENVIRONMENT: "test", CACHE: mockKv } as any
    );
    expect(res.status).toBe(429);
  });

  it("rejects oversized (>5MB) uploads on email and qr endpoints with 413", async () => {
    const bigBlob = new Blob([new Uint8Array(5 * 1024 * 1024 + 10)], { type: "application/octet-stream" });
    for (const path of ["/api/v1/analyze/email", "/api/v1/analyze/qr"]) {
      const form = new FormData();
      form.append("file", bigBlob, "big.bin");
      const res = await app.fetch(
        new Request(`http://localhost${path}`, { method: "POST", body: form }),
        { ENVIRONMENT: "test", INFERENCE_URL: "http://127.0.0.1:8000" } as any
      );
      expect(res.status).toBe(413);
    }
  });

  it("handles KV errors safely without crashing and rejects malformed multipart", async () => {
    const throwingKv = {
      get: async () => { throw new Error("KV timeout"); },
      put: async () => { throw new Error("KV timeout"); },
    };
    const res = await app.fetch(
      new Request("http://localhost/api/v1/analyze/text", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text: "Valid message" }),
      }),
      { ENVIRONMENT: "test", CACHE: throwingKv } as any
    );
    // KV failure fails closed (503 Rate limiter unavailable)
    expect(res.status).toBe(503);
    const errBody = (await res.json()) as { error: string };
    expect(errBody.error).toContain("Rate limiter unavailable");

    // Empty file and invalid extension are rejected before reaching INFERENCE_URL
    const emptyForm = new FormData();
    emptyForm.append("file", new Blob([], { type: "message/rfc822" }), "empty.eml");
    const emptyRes = await app.fetch(
      new Request("http://localhost/api/v1/analyze/email", { method: "POST", body: emptyForm }),
      { ENVIRONMENT: "test", INFERENCE_URL: "http://127.0.0.1:8000" } as any
    );
    expect(emptyRes.status).toBe(400);

    const badExtForm = new FormData();
    badExtForm.append("file", new Blob(["abc"], { type: "text/plain" }), "evil.exe");
    const badExtRes = await app.fetch(
      new Request("http://localhost/api/v1/analyze/qr", { method: "POST", body: badExtForm }),
      { ENVIRONMENT: "test", INFERENCE_URL: "http://127.0.0.1:8000" } as any
    );
    expect(badExtRes.status).toBe(400);

    // Missing CACHE binding in staging fails closed (503)
    const noKvStaging = await app.fetch(
      new Request("http://localhost/api/v1/analyze/text", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text: "Valid message" }),
      }),
      { ENVIRONMENT: "staging" } as any
    );
    expect(noKvStaging.status).toBe(503);

    // Invalid Origin in staging does not receive ACAO
    const badCors = await app.fetch(
      new Request("http://localhost/api/health", {
        headers: { Origin: "https://evil.example.com" },
      }),
      { ENVIRONMENT: "staging", ALLOWED_ORIGIN: "https://phishlens-staging.pages.dev" } as any
    );
    expect(badCors.headers.get("Access-Control-Allow-Origin")).toBeNull();

    const badMultipart = await app.fetch(
      new Request("http://localhost/api/v1/analyze/email", {
        method: "POST",
        headers: { "Content-Type": "multipart/form-data; boundary=invalid" },
        body: "not-valid-multipart",
      }),
      { ENVIRONMENT: "test", INFERENCE_URL: "http://127.0.0.1:8000" } as any
    );
    expect(badMultipart.status).toBe(400);
  });
});
