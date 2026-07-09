import type { AnalysisResult, Assumptions, HistoryResponse } from "./types";

const API_BASE = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000";

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...(options?.headers ?? {})
    },
    ...options
  });

  if (!response.ok) {
    const message = await response.text();
    throw new Error(message || `Request failed with status ${response.status}`);
  }

  return response.json() as Promise<T>;
}

export function analyzeText(meal: string, assumptions: Assumptions): Promise<AnalysisResult> {
  return request<AnalysisResult>("/analyze/text", {
    method: "POST",
    body: JSON.stringify({ meal, assumptions })
  });
}

export function analyzeManual(payload: {
  items: Array<{
    name: string;
    carbs_g: number;
    fiber_g: number;
    fat_g: number;
    portion_g: number;
    gi?: number;
  }>;
  assumptions: Assumptions;
}): Promise<AnalysisResult> {
  return request<AnalysisResult>("/analyze/manual", {
    method: "POST",
    body: JSON.stringify(payload)
  });
}

export function saveFeedback(payload: {
  analysis_id: number | null;
  meal_label: string;
  predicted_min_mgdl?: number;
  predicted_max_mgdl?: number;
  observed_delta_mgdl: number;
  minutes_after_meal: number;
  notes?: string;
}) {
  return request("/feedback", {
    method: "POST",
    body: JSON.stringify(payload)
  });
}

export function getHistory(): Promise<HistoryResponse> {
  return request<HistoryResponse>("/history");
}

