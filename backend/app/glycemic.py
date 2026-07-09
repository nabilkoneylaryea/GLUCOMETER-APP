from __future__ import annotations

import re
from statistics import mean

from app.gi_table import lookup_gi
from app.schemas import (
    Confidence,
    ExplanationStep,
    GlCategory,
    MealAnalysisResponse,
    MealAssumptions,
    MealItemInput,
    MealItemResult,
)


COOKING_MULTIPLIERS: dict[str, float] = {
    "raw": 1.0,
    "boiled": 0.9,
    "steamed": 0.95,
    "baked": 1.1,
    "fried": 1.15,
    "roasted": 1.2,
    "microwaved": 1.05,
    "pressure_cooked": 0.8,
    "al_dente": 0.85,
    "overcooked": 1.25,
    "mashed": 1.3,
    "cooled": 0.85,
    "reheated": 0.9,
}

RIPENESS_MULTIPLIERS: dict[str, float] = {
    "unripe": 0.75,
    "slightly_unripe": 0.88,
    "ripe": 1.0,
    "overripe": 1.2,
}

LOCAL_NUTRITION: dict[str, dict[str, float]] = {
    "white rice": {"carbs_g": 28, "fiber_g": 0.4, "fat_g": 0.3, "portion_g": 100},
    "brown rice": {"carbs_g": 25.6, "fiber_g": 1.8, "fat_g": 1.0, "portion_g": 100},
    "basmati rice": {"carbs_g": 25, "fiber_g": 0.8, "fat_g": 0.4, "portion_g": 100},
    "pasta": {"carbs_g": 30.9, "fiber_g": 1.8, "fat_g": 0.9, "portion_g": 140},
    "spaghetti": {"carbs_g": 30.9, "fiber_g": 1.8, "fat_g": 0.9, "portion_g": 140},
    "oats": {"carbs_g": 27, "fiber_g": 4, "fat_g": 3, "portion_g": 100},
    "banana": {"carbs_g": 23, "fiber_g": 2.6, "fat_g": 0.3, "portion_g": 118},
    "apple": {"carbs_g": 25, "fiber_g": 4.4, "fat_g": 0.3, "portion_g": 182},
    "sweet potato": {"carbs_g": 20.1, "fiber_g": 3, "fat_g": 0.1, "portion_g": 100},
    "white potato": {"carbs_g": 21.2, "fiber_g": 2.2, "fat_g": 0.1, "portion_g": 100},
    "lentils": {"carbs_g": 20, "fiber_g": 7.9, "fat_g": 0.4, "portion_g": 100},
    "chickpeas": {"carbs_g": 27.4, "fiber_g": 7.6, "fat_g": 2.6, "portion_g": 100},
    "pizza": {"carbs_g": 33, "fiber_g": 2.3, "fat_g": 10, "portion_g": 107},
    "chicken": {"carbs_g": 0, "fiber_g": 0, "fat_g": 3.6, "portion_g": 100},
    "broccoli": {"carbs_g": 7, "fiber_g": 3.3, "fat_g": 0.4, "portion_g": 100},
}


def split_meal_text(meal: str) -> list[str]:
    parts = re.split(r",|\band\b|\+|&", meal.lower())
    cleaned = [part.strip(" .") for part in parts if part.strip(" .")]
    return cleaned or [meal.strip()]


def gl_category(glycemic_load: float) -> GlCategory:
    if glycemic_load <= 10:
        return "low"
    if glycemic_load <= 19:
        return "moderate"
    return "high"


def estimate_glucose_rise(total_gl: float, confidence_level: str) -> dict[str, float]:
    center = total_gl * 2.1
    uncertainty = {"high": 8, "medium": 14, "low": 22}.get(confidence_level, 18)
    return {
        "min": round(max(0, center - uncertainty), 1),
        "max": round(center + uncertainty, 1),
    }


def analyze_text(meal: str, assumptions: MealAssumptions) -> MealAnalysisResponse:
    item_inputs = [MealItemInput(name=name) for name in split_meal_text(meal)]
    return analyze_manual(item_inputs, assumptions, source="text", meal_label=meal)


def analyze_manual(
    items: list[MealItemInput],
    assumptions: MealAssumptions,
    source: str = "manual",
    meal_label: str | None = None,
) -> MealAnalysisResponse:
    item_results = [analyze_item(item, assumptions) for item in items]
    total_gl = round(sum(item.glycemic_load for item in item_results), 2)
    levels = [item.confidence.level for item in item_results]
    overall_level = rollup_confidence(levels)
    response_explanation = [
        ExplanationStep(
            label="Meal total",
            detail=f"Summed glycemic load across {len(item_results)} item(s).",
            effect=f"Total GL {total_gl}",
        ),
        ExplanationStep(
            label="Personalization",
            detail="No personal glucose model is active in the MVP; this is a population-style estimate.",
            effect="Estimate range widened",
        ),
    ]

    return MealAnalysisResponse(
        source=source,  # type: ignore[arg-type]
        meal_label=meal_label or ", ".join(item.name for item in items),
        items=item_results,
        total_glycemic_load=total_gl,
        overall_category=gl_category(total_gl),
        estimated_glucose_rise_mgdl=estimate_glucose_rise(total_gl, overall_level),
        confidence=Confidence(level=overall_level, reasons=rollup_reasons(item_results)),
        explanation=response_explanation,
        safety_note="Educational estimate only. This is not medical advice or a dosing recommendation.",
    )


def analyze_item(item: MealItemInput, assumptions: MealAssumptions) -> MealItemResult:
    gi_entry = lookup_gi(item.name)
    matched_food = gi_entry["food"] if gi_entry else None
    base_gi = item.gi if item.gi is not None else (gi_entry["gi"] if gi_entry else 55)
    nutrition = resolve_nutrition(item, matched_food)
    explanation: list[ExplanationStep] = []
    confidence_reasons: list[str] = []

    if item.gi is not None:
        confidence_reasons.append("Manual GI supplied")
        explanation.append(ExplanationStep(label="GI source", detail="Used manually supplied GI.", effect=str(base_gi)))
    elif gi_entry:
        match_type = gi_entry["match_type"]
        confidence_reasons.append(f"{match_type.title()} GI table match")
        explanation.append(
            ExplanationStep(
                label="GI source",
                detail=f"Matched {item.name} to {matched_food} in the local GI table.",
                effect=f"Base GI {base_gi}",
            )
        )
    else:
        confidence_reasons.append("No GI match; used generic medium GI fallback")
        explanation.append(
            ExplanationStep(
                label="GI source",
                detail="No local GI match was found, so the MVP used a generic medium GI fallback.",
                effect="Base GI 55",
            )
        )

    adjusted_gi = apply_gi_adjustments(base_gi, item, assumptions, explanation)
    net_carbs = max(0, nutrition["carbs_g"] - nutrition["fiber_g"])
    glycemic_load = round((adjusted_gi * net_carbs) / 100, 2)
    confidence = item_confidence(item, gi_entry, nutrition["source"], confidence_reasons)

    explanation.append(
        ExplanationStep(
            label="Available carbohydrates",
            detail=f"Carbs minus fiber: {nutrition['carbs_g']}g - {nutrition['fiber_g']}g.",
            effect=f"{round(net_carbs, 2)}g net carbs",
        )
    )
    explanation.append(
        ExplanationStep(
            label="Glycemic load",
            detail="Adjusted GI multiplied by available carbohydrates, divided by 100.",
            effect=str(glycemic_load),
        )
    )

    return MealItemResult(
        name=item.name,
        matched_food=matched_food,
        base_gi=int(base_gi),
        adjusted_gi=adjusted_gi,
        carbs_g=round(nutrition["carbs_g"], 2),
        net_carbs_g=round(net_carbs, 2),
        fiber_g=round(nutrition["fiber_g"], 2),
        fat_g=round(nutrition["fat_g"], 2),
        portion_g=round(nutrition["portion_g"], 2),
        glycemic_load=glycemic_load,
        gl_category=gl_category(glycemic_load),
        confidence=confidence,
        explanation=explanation,
    )


def resolve_nutrition(item: MealItemInput, matched_food: str | None) -> dict[str, float | str]:
    if item.carbs_g is not None:
        return {
            "carbs_g": item.carbs_g,
            "fiber_g": item.fiber_g,
            "fat_g": item.fat_g,
            "portion_g": item.portion_g,
            "source": "manual",
        }

    if matched_food and matched_food in LOCAL_NUTRITION:
        reference = LOCAL_NUTRITION[matched_food]
        scale = item.portion_g / reference["portion_g"]
        return {
            "carbs_g": reference["carbs_g"] * scale,
            "fiber_g": reference["fiber_g"] * scale,
            "fat_g": reference["fat_g"] * scale,
            "portion_g": item.portion_g,
            "source": "local",
        }

    return {
        "carbs_g": 25.0,
        "fiber_g": item.fiber_g,
        "fat_g": item.fat_g,
        "portion_g": item.portion_g,
        "source": "fallback",
    }


def apply_gi_adjustments(
    base_gi: float,
    item: MealItemInput,
    assumptions: MealAssumptions,
    explanation: list[ExplanationStep],
) -> float:
    adjusted = float(base_gi)
    cooking_multiplier = COOKING_MULTIPLIERS.get(assumptions.cooking_method, 1.0)
    adjusted *= cooking_multiplier
    if cooking_multiplier != 1.0:
        explanation.append(
            ExplanationStep(
                label="Cooking method",
                detail=f"Applied {assumptions.cooking_method} multiplier.",
                effect=f"x{cooking_multiplier}",
            )
        )

    ripeness_multiplier = RIPENESS_MULTIPLIERS.get(assumptions.ripeness, 1.0)
    adjusted *= ripeness_multiplier
    if ripeness_multiplier != 1.0:
        explanation.append(
            ExplanationStep(
                label="Ripeness",
                detail=f"Applied {assumptions.ripeness} multiplier.",
                effect=f"x{ripeness_multiplier}",
            )
        )

    if item.fat_g:
        reduction = min(item.fat_g * 0.3, 10)
        adjusted -= reduction
        explanation.append(ExplanationStep(label="Fat", detail="Fat can slow gastric emptying.", effect=f"-{round(reduction, 1)} GI"))

    if item.fiber_g:
        reduction = min(item.fiber_g * 0.5, 15)
        adjusted -= reduction
        explanation.append(ExplanationStep(label="Fiber", detail="Fiber can reduce glycemic impact.", effect=f"-{round(reduction, 1)} GI"))

    if assumptions.vinegar_added:
        adjusted *= 0.8
        explanation.append(ExplanationStep(label="Vinegar", detail="Acid was included in the assumptions.", effect="x0.8 GI"))

    if assumptions.whole_vs_processed == "processed":
        adjusted *= 1.1
        explanation.append(ExplanationStep(label="Processing", detail="Processed state can increase glycemic response.", effect="x1.1 GI"))
    elif assumptions.whole_vs_processed == "ground":
        adjusted *= 1.15
        explanation.append(ExplanationStep(label="Processing", detail="Ground state can increase glycemic response.", effect="x1.15 GI"))

    return round(max(0, min(100, adjusted)), 1)


def item_confidence(
    item: MealItemInput,
    gi_entry: dict | None,
    nutrition_source: str,
    reasons: list[str],
) -> Confidence:
    score = 0
    if item.gi is not None or (gi_entry and gi_entry["match_type"] == "exact"):
        score += 2
    elif gi_entry:
        score += 1

    if item.carbs_g is not None or nutrition_source in {"local", "manual"}:
        score += 2
        reasons.append(f"{nutrition_source.title()} nutrition data used")
    else:
        reasons.append("Generic nutrition fallback used")

    if score >= 4:
        level = "high"
    elif score >= 2:
        level = "medium"
    else:
        level = "low"

    return Confidence(level=level, reasons=reasons)


def rollup_confidence(levels: list[str]) -> str:
    if "low" in levels:
        return "low"
    if "medium" in levels:
        return "medium"
    return "high"


def rollup_reasons(items: list[MealItemResult]) -> list[str]:
    reasons = []
    if items:
        reasons.append(f"Item confidence levels: {', '.join(item.confidence.level for item in items)}")
        reasons.append(f"Average item GL: {round(mean(item.glycemic_load for item in items), 2)}")
    return reasons

