from app.glycemic import analyze_manual, analyze_text, gl_category
from app.schemas import MealAssumptions, MealItemInput


def test_gl_category_thresholds():
    assert gl_category(10) == "low"
    assert gl_category(10.1) == "moderate"
    assert gl_category(19) == "moderate"
    assert gl_category(19.1) == "high"


def test_text_analysis_returns_confidence_and_explanation():
    result = analyze_text("white rice and chicken", MealAssumptions(cooking_method="boiled"))

    assert result.total_glycemic_load > 0
    assert result.confidence.level in {"high", "medium", "low"}
    assert result.explanation
    assert len(result.items) == 2


def test_manual_analysis_uses_supplied_carbs_and_gi():
    result = analyze_manual(
        [
            MealItemInput(
                name="custom meal",
                gi=60,
                carbs_g=30,
                fiber_g=5,
                fat_g=2,
                portion_g=100,
            )
        ],
        MealAssumptions(vinegar_added=True),
    )

    item = result.items[0]
    assert item.base_gi == 60
    assert item.net_carbs_g == 25
    assert item.adjusted_gi < 60
    assert item.confidence.level == "high"

