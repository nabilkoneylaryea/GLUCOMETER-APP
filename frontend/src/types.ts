export type ConfidenceLevel = "high" | "medium" | "low";
export type GlCategory = "low" | "moderate" | "high";

export interface Assumptions {
  cooking_method: string;
  ripeness: string;
  vinegar_added: boolean;
  whole_vs_processed: string;
}

export interface Confidence {
  level: ConfidenceLevel;
  reasons: string[];
}

export interface ExplanationStep {
  label: string;
  detail: string;
  effect?: string | null;
}

export interface MealItemResult {
  name: string;
  matched_food: string | null;
  base_gi: number;
  adjusted_gi: number;
  carbs_g: number;
  net_carbs_g: number;
  fiber_g: number;
  fat_g: number;
  portion_g: number;
  glycemic_load: number;
  gl_category: GlCategory;
  confidence: Confidence;
  explanation: ExplanationStep[];
}

export interface AnalysisResult {
  id: number | null;
  created_at: string | null;
  source: "text" | "manual" | "photo";
  meal_label: string;
  items: MealItemResult[];
  total_glycemic_load: number;
  overall_category: GlCategory;
  estimated_glucose_rise_mgdl: {
    min: number;
    max: number;
  };
  confidence: Confidence;
  explanation: ExplanationStep[];
  safety_note: string;
}

export interface HistoryResponse {
  analyses: AnalysisResult[];
  feedback: Array<{
    id: number;
    created_at: string;
    analysis_id: number | null;
    meal_label: string;
    observed_delta_mgdl: number;
    minutes_after_meal: number;
    notes?: string | null;
  }>;
}

