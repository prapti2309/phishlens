import { useEffect, useState } from "react";
import { apiUrl } from "../lib/api";

interface ModelInfo {
  model_version: string;
  model_loaded: boolean;
  threshold: number;
  model_type: string;
}

export function ModelInsightsPage() {
  const [info, setInfo] = useState<ModelInfo | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetch(apiUrl("/api/v1/model/insights"))
      .then(async (res) => {
        if (!res.ok) throw new Error(`API returned ${res.status}`);
        return res.json();
      })
      .then(setInfo)
      .catch((err) => setError(err instanceof Error ? err.message : "Unavailable"));
  }, []);

  return (
    <div>
      <h2 style={{ margin: "0 0 0.25rem 0" }}>Model Insights</h2>
      <p style={{ color: "var(--muted)", marginTop: 0 }}>
        Live production model metadata from `/api/v1/model/insights`.
      </p>
      {error && (
        <div className="sn-card" style={{ borderColor: "var(--danger)", color: "var(--danger)" }}>
          Model insights unavailable: {error}
        </div>
      )}
      {info && (
        <div className="sn-card">
          <div><strong>Model:</strong> {info.model_type}</div>
          <div style={{ color: "var(--muted)", marginTop: "0.35rem" }}>
            Version: v{info.model_version} · Threshold: {info.threshold} · Loaded: {String(info.model_loaded)}
          </div>
        </div>
      )}
    </div>
  );
}
