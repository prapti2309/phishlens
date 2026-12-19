import { betterAuth } from "better-auth";
import { drizzleAdapter } from "@better-auth/drizzle-adapter";
import { drizzle } from "drizzle-orm/d1";
import * as schema from "./db/schema";

export interface AuthEnv {
  DB?: D1Database;
  BETTER_AUTH_SECRET?: string;
  BETTER_AUTH_URL?: string;
  ALLOWED_ORIGIN?: string;
}

export function createAuth(env: AuthEnv) {
  if (!env.DB) {
    throw new Error("D1 binding (DB) is required for Better Auth.");
  }
  const db = drizzle(env.DB, { schema });
  const baseURL = env.BETTER_AUTH_URL || "http://127.0.0.1:8787";
  const isHttps = baseURL.startsWith("https://");
  return betterAuth({
    database: drizzleAdapter(db, {
      provider: "sqlite",
      schema,
    }),
    secret: env.BETTER_AUTH_SECRET || "dev-only-secret-change-in-production-32chars",
    baseURL,
    trustedOrigins: [env.ALLOWED_ORIGIN || "http://localhost:5173"],
    emailAndPassword: {
      enabled: true,
    },
    advanced: {
      ...(isHttps
        ? {
            defaultCookieAttributes: {
              sameSite: "none",
              secure: true,
              httpOnly: true,
            },
          }
        : {}),
      ipAddress: {
        ipAddressHeaders: ["cf-connecting-ip"],
      },
    },
  });
}
