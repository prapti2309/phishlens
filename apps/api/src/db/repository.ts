import { and, desc, eq } from "drizzle-orm";
import { drizzle } from "drizzle-orm/d1";
import { analyses, feedback, user } from "./schema";
import * as schema from "./schema";

export function getDb(d1: D1Database) {
  return drizzle(d1, { schema });
}

export async function createAnalysisRecord(
  d1: D1Database,
  authenticatedUserId: string,
  data: {
    inputType: string;
    inputPreview: string;
    predictedClass: string;
    confidence: number;
    threatScore: number;
    modelVersion: string;
    analysisResult: string;
    createdAt: string;
  }
) {
  const db = getDb(d1);
  return db
    .insert(analyses)
    .values({
      userId: authenticatedUserId,
      ...data,
    })
    .returning()
    .get();
}

export async function listUserAnalyses(d1: D1Database, authenticatedUserId: string, limit = 100) {
  const db = getDb(d1);
  return db
    .select()
    .from(analyses)
    .where(eq(analyses.userId, authenticatedUserId))
    .orderBy(desc(analyses.id))
    .limit(limit)
    .all();
}

export async function getUserAnalysisById(
  d1: D1Database,
  authenticatedUserId: string,
  analysisId: number
) {
  const db = getDb(d1);
  return db
    .select()
    .from(analyses)
    .where(and(eq(analyses.id, analysisId), eq(analyses.userId, authenticatedUserId)))
    .get();
}

export async function deleteUserAnalysis(
  d1: D1Database,
  authenticatedUserId: string,
  analysisId: number
): Promise<boolean> {
  const db = getDb(d1);
  const res = await db
    .delete(analyses)
    .where(and(eq(analyses.id, analysisId), eq(analyses.userId, authenticatedUserId)))
    .returning({ id: analyses.id })
    .all();
  return res.length > 0;
}

export async function createUserFeedback(
  d1: D1Database,
  authenticatedUserId: string,
  analysisId: number,
  feedbackType: string,
  comments?: string
) {
  const owned = await getUserAnalysisById(d1, authenticatedUserId, analysisId);
  if (!owned) {
    return null;
  }
  const db = getDb(d1);
  return db
    .insert(feedback)
    .values({
      userId: authenticatedUserId,
      analysisId,
      feedbackType,
      comments: comments || null,
      status: "pending",
      createdAt: new Date().toISOString(),
    })
    .returning()
    .get();
}

export async function deleteUserAccountData(d1: D1Database, authenticatedUserId: string) {
  const db = getDb(d1);
  await db.delete(feedback).where(eq(feedback.userId, authenticatedUserId)).run();
  await db.delete(analyses).where(eq(analyses.userId, authenticatedUserId)).run();
  await db.delete(user).where(eq(user.id, authenticatedUserId)).run();
}
