import { FormEvent, useEffect, useMemo, useState } from "react";
import { analyzeManual, analyzeText, getHistory, saveFeedback } from "./api";
import type { AnalysisResult, Assumptions, HistoryResponse } from "./types";

const defaultAssumptions: Assumptions = {
  cooking_method: "raw",
  ripeness: "ripe",
  vinegar_added: false,
  whole_vs_processed: "whole"
};

const cookingOptions = ["raw", "boiled", "steamed", "baked", "fried", "roasted", "cooled", "reheated", "mashed"];

export function App() {
  const [mode, setMode] = useState<"text" | "manual" | "photo">("text");
  const [meal, setMeal] = useState("white rice and chicken");
  const [manualItem, setManualItem] = useState({
    name: "custom meal",
    gi: 60,
    carbs_g: 30,
    fiber_g: 5,
    fat_g: 2,
    portion_g: 100
  });
  const [assumptions, setAssumptions] = useState(defaultAssumptions);
  const [result, setResult] = useState<AnalysisResult | null>(null);
  const [history, setHistory] = useState<HistoryResponse | null>(null);
  const [observedDelta, setObservedDelta] = useState("");
  const [notes, setNotes] = useState("");
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState<string | null>(null);

  useEffect(() => {
    void refreshHistory();
  }, []);

  const categoryLabel = useMemo(() => {
    if (!result) return "No result yet";
    return `${result.overall_category} glycemic load`;
  }, [result]);

  async function refreshHistory() {
    try {
      setHistory(await getHistory());
    } catch {
      setHistory(null);
    }
  }

  async function handleAnalyze(event: FormEvent) {
    event.preventDefault();
    setLoading(true);
    setMessage(null);

    try {
      const nextResult =
        mode === "manual"
          ? await analyzeManual({ items: [manualItem], assumptions })
          : await analyzeText(meal, assumptions);
      setResult(nextResult);
      setMessage("Analysis saved to local history.");
      await refreshHistory();
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Analysis failed.");
    } finally {
      setLoading(false);
    }
  }

  async function handleFeedback(event: FormEvent) {
    event.preventDefault();
    if (!result || !observedDelta) return;
    setLoading(true);
    setMessage(null);

    try {
      await saveFeedback({
        analysis_id: result.id,
        meal_label: result.meal_label,
        predicted_min_mgdl: result.estimated_glucose_rise_mgdl.min,
        predicted_max_mgdl: result.estimated_glucose_rise_mgdl.max,
        observed_delta_mgdl: Number(observedDelta),
        minutes_after_meal: 60,
        notes
      });
      setObservedDelta("");
      setNotes("");
      setMessage("Feedback saved.");
      await refreshHistory();
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Could not save feedback.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="app-shell">
      <section className="workspace">
        <header className="topbar">
          <div>
            <p className="eyebrow">Local MVP</p>
            <h1>GLUCOMETER-APP</h1>
          </div>
          <p className="safety">Educational estimates only. Not medical advice.</p>
        </header>

        <div className="layout">
          <section className="panel input-panel">
            <div className="tabs" aria-label="Input mode">
              <button className={mode === "text" ? "active" : ""} onClick={() => setMode("text")} type="button">
                Text
              </button>
              <button className={mode === "manual" ? "active" : ""} onClick={() => setMode("manual")} type="button">
                Manual
              </button>
              <button className={mode === "photo" ? "active" : ""} onClick={() => setMode("photo")} type="button">
                Photo
              </button>
            </div>

            <form onSubmit={handleAnalyze}>
              {mode === "text" && (
                <label className="field">
                  <span>Meal description</span>
                  <textarea value={meal} onChange={(event) => setMeal(event.target.value)} rows={4} />
                </label>
              )}

              {mode === "manual" && (
                <div className="manual-grid">
                  <label className="field">
                    <span>Food name</span>
                    <input value={manualItem.name} onChange={(event) => setManualItem({ ...manualItem, name: event.target.value })} />
                  </label>
                  <NumberField label="GI" value={manualItem.gi} onChange={(value) => setManualItem({ ...manualItem, gi: value })} />
                  <NumberField label="Carbs g" value={manualItem.carbs_g} onChange={(value) => setManualItem({ ...manualItem, carbs_g: value })} />
                  <NumberField label="Fiber g" value={manualItem.fiber_g} onChange={(value) => setManualItem({ ...manualItem, fiber_g: value })} />
                  <NumberField label="Fat g" value={manualItem.fat_g} onChange={(value) => setManualItem({ ...manualItem, fat_g: value })} />
                  <NumberField label="Portion g" value={manualItem.portion_g} onChange={(value) => setManualItem({ ...manualItem, portion_g: value })} />
                </div>
              )}

              {mode === "photo" && (
                <div className="photo-placeholder">
                  <input type="file" accept="image/*" disabled />
                  <p>Photo upload is intentionally parked until the text/manual loop is solid.</p>
                </div>
              )}

              <section className="assumptions">
                <h2>Assumptions</h2>
                <div className="controls">
                  <label className="field">
                    <span>Cooking</span>
                    <select
                      value={assumptions.cooking_method}
                      onChange={(event) => setAssumptions({ ...assumptions, cooking_method: event.target.value })}
                    >
                      {cookingOptions.map((option) => (
                        <option key={option} value={option}>
                          {option.replace("_", " ")}
                        </option>
                      ))}
                    </select>
                  </label>
                  <label className="field">
                    <span>Ripeness</span>
                    <select value={assumptions.ripeness} onChange={(event) => setAssumptions({ ...assumptions, ripeness: event.target.value })}>
                      <option value="unripe">unripe</option>
                      <option value="slightly_unripe">slightly unripe</option>
                      <option value="ripe">ripe</option>
                      <option value="overripe">overripe</option>
                    </select>
                  </label>
                  <label className="field">
                    <span>Food state</span>
                    <select
                      value={assumptions.whole_vs_processed}
                      onChange={(event) => setAssumptions({ ...assumptions, whole_vs_processed: event.target.value })}
                    >
                      <option value="whole">whole</option>
                      <option value="processed">processed</option>
                      <option value="ground">ground</option>
                    </select>
                  </label>
                  <label className="check-row">
                    <input
                      type="checkbox"
                      checked={assumptions.vinegar_added}
                      onChange={(event) => setAssumptions({ ...assumptions, vinegar_added: event.target.checked })}
                    />
                    Vinegar or acid included
                  </label>
                </div>
              </section>

              <button className="primary" disabled={loading || mode === "photo"}>
                {loading ? "Analyzing..." : result ? "Recalculate" : "Analyze"}
              </button>
            </form>
            {message && <p className="message">{message}</p>}
          </section>

          <section className="panel results-panel">
            <div className="result-header">
              <div>
                <p className="eyebrow">Result</p>
                <h2>{categoryLabel}</h2>
              </div>
              {result && <span className={`badge ${result.confidence.level}`}>{result.confidence.level} confidence</span>}
            </div>

            {!result && <p className="empty-state">Analyze a meal to see glycemic load, confidence, and the reasoning trail.</p>}

            {result && (
              <>
                <div className="metric-row">
                  <Metric label="Total GL" value={result.total_glycemic_load.toString()} />
                  <Metric
                    label="Estimated rise"
                    value={`${result.estimated_glucose_rise_mgdl.min}-${result.estimated_glucose_rise_mgdl.max}`}
                    suffix="mg/dL"
                  />
                  <Metric label="Items" value={result.items.length.toString()} />
                </div>

                <section className="item-list">
                  {result.items.map((item) => (
                    <article className="item-card" key={`${item.name}-${item.glycemic_load}`}>
                      <div>
                        <h3>{item.name}</h3>
                        <p>{item.matched_food ? `Matched ${item.matched_food}` : "No table match"}</p>
                      </div>
                      <dl>
                        <div>
                          <dt>Adjusted GI</dt>
                          <dd>{item.adjusted_gi}</dd>
                        </div>
                        <div>
                          <dt>Net carbs</dt>
                          <dd>{item.net_carbs_g}g</dd>
                        </div>
                        <div>
                          <dt>GL</dt>
                          <dd>{item.glycemic_load}</dd>
                        </div>
                      </dl>
                    </article>
                  ))}
                </section>

                <section>
                  <h3>Why this result?</h3>
                  <ul className="explanation">
                    {[...result.items.flatMap((item) => item.explanation.slice(0, 3)), ...result.explanation].map((step, index) => (
                      <li key={`${step.label}-${index}`}>
                        <strong>{step.label}</strong>
                        <span>{step.detail}</span>
                        {step.effect && <em>{step.effect}</em>}
                      </li>
                    ))}
                  </ul>
                </section>

                <form className="feedback-form" onSubmit={handleFeedback}>
                  <h3>Log what happened</h3>
                  <label className="field">
                    <span>Observed glucose change mg/dL</span>
                    <input value={observedDelta} onChange={(event) => setObservedDelta(event.target.value)} type="number" />
                  </label>
                  <label className="field">
                    <span>Notes</span>
                    <input value={notes} onChange={(event) => setNotes(event.target.value)} placeholder="Optional" />
                  </label>
                  <button className="secondary" disabled={!observedDelta || loading}>
                    Save feedback
                  </button>
                </form>
              </>
            )}
          </section>
        </div>

        <section className="history">
          <h2>Recent local history</h2>
          {!history?.analyses.length && <p>No saved analyses yet.</p>}
          <div className="history-list">
            {history?.analyses.slice(0, 6).map((entry) => (
              <button className="history-row" key={entry.id ?? entry.meal_label} onClick={() => setResult(entry)} type="button">
                <span>{entry.meal_label}</span>
                <strong>{entry.overall_category}</strong>
                <em>GL {entry.total_glycemic_load}</em>
              </button>
            ))}
          </div>
        </section>
      </section>
    </main>
  );
}

function NumberField({ label, value, onChange }: { label: string; value: number; onChange: (value: number) => void }) {
  return (
    <label className="field">
      <span>{label}</span>
      <input value={value} min={0} onChange={(event) => onChange(Number(event.target.value))} type="number" />
    </label>
  );
}

function Metric({ label, value, suffix }: { label: string; value: string; suffix?: string }) {
  return (
    <div className="metric">
      <span>{label}</span>
      <strong>{value}</strong>
      {suffix && <em>{suffix}</em>}
    </div>
  );
}

