from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from app.gi_table import GI_TABLE, categories
from app.glycemic import COOKING_MULTIPLIERS, RIPENESS_MULTIPLIERS, analyze_manual, analyze_text
from app.schemas import FeedbackRequest, ManualAnalyzeRequest, TextAnalyzeRequest
from app.storage import init_db, list_analyses, list_feedback, save_analysis, save_feedback


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="GLUCOMETER-APP API",
    description="Local glycemic meal analysis API with confidence and explanation metadata.",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "GLUCOMETER-APP API"}


@app.get("/reference/options")
def reference_options() -> dict:
    return {
        "cooking_methods": COOKING_MULTIPLIERS,
        "ripeness_levels": RIPENESS_MULTIPLIERS,
        "food_states": ["whole", "processed", "ground"],
        "gi_categories": {
            "low": "0-55",
            "medium": "56-69",
            "high": "70-100",
        },
        "gl_categories": {
            "low": "0-10",
            "moderate": "11-19",
            "high": "20+",
        },
    }


@app.get("/gi/table")
def gi_table(category: str | None = None) -> dict:
    if category:
        return {key: value for key, value in GI_TABLE.items() if value["category"] == category}
    return GI_TABLE


@app.get("/gi/categories")
def gi_categories() -> dict[str, list[str]]:
    return {"categories": categories()}


@app.post("/analyze/text")
def analyze_text_endpoint(request: TextAnalyzeRequest):
    analysis = analyze_text(request.meal, request.assumptions)
    return save_analysis(analysis)


@app.post("/analyze/manual")
def analyze_manual_endpoint(request: ManualAnalyzeRequest):
    analysis = analyze_manual(request.items, request.assumptions)
    return save_analysis(analysis)


@app.post("/analyze/photo")
async def analyze_photo_endpoint(file: UploadFile = File(...)):
    await file.read()
    return {
        "status": "not_implemented",
        "message": "Photo upload is reserved for the next iteration. Use text or manual analysis for the MVP core loop.",
    }


@app.post("/feedback")
def submit_feedback(request: FeedbackRequest):
    return save_feedback(request)


@app.get("/history")
def history(limit: int = 25):
    return {"analyses": list_analyses(limit=limit), "feedback": list_feedback(limit=limit)}

