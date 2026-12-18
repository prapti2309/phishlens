import { describe, expect, it } from "vitest";
import app from "./index";

describe("PhishLens Workers API", () => {
  it("returns healthy status on GET /api/health", async () => {
    const res = await app.fetch(new Request("http://localhost/api/health"), { ENVIRONMENT: "test" } as any);
    expect(res.status).toBe(200);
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
    }
  });
});
