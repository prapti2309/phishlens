-- PhishLens PostgreSQL / Supabase Migration 001
-- Creates the analyses table with user_id isolation and Row Level Security (RLS).

CREATE TABLE IF NOT EXISTS public.analyses (
    id BIGSERIAL PRIMARY KEY,
    user_id TEXT,
    timestamp TEXT NOT NULL,
    original_input TEXT NOT NULL,
    classification TEXT NOT NULL,
    text_score DOUBLE PRECISION NOT NULL,
    url_score DOUBLE PRECISION,
    combined_score DOUBLE PRECISION NOT NULL,
    explanation_json TEXT NOT NULL,
    model_version TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_analyses_user_id ON public.analyses (user_id);
CREATE INDEX IF NOT EXISTS idx_analyses_classification ON public.analyses (classification);

-- Enable Row Level Security (RLS) for Supabase Auth user isolation
ALTER TABLE public.analyses ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Users can view their own analyses"
    ON public.analyses
    FOR SELECT
    USING (auth.uid()::text = user_id);

CREATE POLICY "Users can insert their own analyses"
    ON public.analyses
    FOR INSERT
    WITH CHECK (auth.uid()::text = user_id);

CREATE POLICY "Users can delete their own analyses"
    ON public.analyses
    FOR DELETE
    USING (auth.uid()::text = user_id);
