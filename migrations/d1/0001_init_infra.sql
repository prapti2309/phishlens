-- PhishLens D1 Phase 1 Infrastructure Migration
-- Minimal migration metadata & health-check table for local D1 verification.

CREATE TABLE IF NOT EXISTS _infra_health (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    component TEXT NOT NULL,
    checked_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_infra_health_component ON _infra_health (component);
